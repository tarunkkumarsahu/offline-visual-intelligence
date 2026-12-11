package ai.offlinevisualintelligence

import android.Manifest
import android.content.pm.PackageManager
import android.os.Bundle
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.core.content.ContextCompat
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.Executors
import java.util.concurrent.ScheduledExecutorService
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean

class MainActivity : ComponentActivity() {
    private lateinit var previewView: PreviewView
    private lateinit var serverInput: EditText
    private lateinit var status: TextView
    private var imageCapture: ImageCapture? = null
    private val cameraExecutor = Executors.newSingleThreadExecutor()
    private val uploadExecutor = Executors.newSingleThreadExecutor()
    private var streamScheduler: ScheduledExecutorService? = null
    private val frameInProgress = AtomicBoolean(false)
    private var streaming = false
    private var pendingStart = false

    private val cameraPermission = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted && pendingStart) startCamera()
        else if (!granted) {
            pendingStart = false
            setStatus("Camera permission denied. Camera remains off.")
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        buildScreen()
        // Camera deliberately stays off until the user presses Start Vision.
    }

    private fun buildScreen() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(20, 24, 20, 20)
        }
        val heading = TextView(this).apply {
            text = "OFFLINE VISUAL INTELLIGENCE"
            textSize = 20f
        }
        serverInput = EditText(this).apply {
            hint = "Laptop server URL"
            setSingleLine(true)
            setText("http://192.168.1.10:8000")
        }
        previewView = PreviewView(this).apply {
            scaleType = PreviewView.ScaleType.FILL_CENTER
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f
            )
        }
        status = TextView(this).apply {
            text = "Camera OFF. Press Start Vision when you are ready."
            textSize = 14f
            setPadding(0, 12, 0, 12)
        }
        val start = Button(this).apply {
            text = "Start Vision"
            setOnClickListener { startStreaming() }
        }
        val stop = Button(this).apply {
            text = "Stop Vision"
            setOnClickListener { stopStreaming() }
        }
        root.addView(heading)
        root.addView(serverInput)
        root.addView(previewView)
        root.addView(status)
        root.addView(start)
        root.addView(stop)
        setContentView(root)
    }

    private fun startCamera() {
        val providerFuture = ProcessCameraProvider.getInstance(this)
        providerFuture.addListener({
            val provider = providerFuture.get()
            val preview = Preview.Builder().build().also {
                it.setSurfaceProvider(previewView.surfaceProvider)
            }
            val captureUseCase = ImageCapture.Builder()
                .setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY)
                .build()
            imageCapture = captureUseCase
            try {
                provider.unbindAll()
                provider.bindToLifecycle(
                    this, CameraSelector.DEFAULT_BACK_CAMERA, preview, captureUseCase
                )
                pendingStart = false
                startStreaming()
            } catch (error: Exception) {
                pendingStart = false
                setStatus("Could not start camera: ${error.localizedMessage}")
            }
        }, ContextCompat.getMainExecutor(this))
    }

    private fun startStreaming() {
        if (streaming) return
        val baseUrl = serverInput.text.toString().trim().trimEnd('/')
        if (!baseUrl.startsWith("http://") && !baseUrl.startsWith("https://")) {
            setStatus("Enter a valid laptop server URL.")
            return
        }
        if (imageCapture == null) {
            pendingStart = true
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA)
                == PackageManager.PERMISSION_GRANTED
            ) startCamera() else cameraPermission.launch(Manifest.permission.CAMERA)
            return
        }
        streaming = true
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        setStatus("Vision ON • Sending frames to laptop…")
        streamScheduler = Executors.newSingleThreadScheduledExecutor()
        streamScheduler?.scheduleAtFixedRate({
            captureAndSend(baseUrl)
        }, 0, 700, TimeUnit.MILLISECONDS)
    }

    private fun captureAndSend(baseUrl: String) {
        val capture = imageCapture ?: return
        if (!frameInProgress.compareAndSet(false, true)) return
        val file = File(cacheDir, "ovi-frame.jpg")
        val options = ImageCapture.OutputFileOptions.Builder(file).build()
        capture.takePicture(options, cameraExecutor,
            object : ImageCapture.OnImageSavedCallback {
                override fun onImageSaved(result: ImageCapture.OutputFileResults) {
                    uploadExecutor.execute {
                        try {
                            val connection = (URL("$baseUrl/api/frame").openConnection()
                                as HttpURLConnection).apply {
                                requestMethod = "POST"
                                connectTimeout = 2500
                                readTimeout = 2500
                                doOutput = true
                                setRequestProperty("Content-Type", "image/jpeg")
                                setRequestProperty("X-Device-ID", "android-phone")
                            }
                            connection.outputStream.use { output ->
                                file.inputStream().use { input -> input.copyTo(output) }
                            }
                            val code = connection.responseCode
                            connection.disconnect()
                            runOnUiThread {
                                if (streaming) setStatus(
                                    if (code in 200..299) "Vision ON • Laptop connected"
                                    else "Laptop returned HTTP $code"
                                )
                            }
                        } catch (error: Exception) {
                            runOnUiThread {
                                if (streaming) setStatus(
                                    "Sending failed: ${error.localizedMessage}"
                                )
                            }
                        } finally {
                            file.delete()
                            frameInProgress.set(false)
                        }
                    }
                }

                override fun onError(exception: ImageCaptureException) {
                    frameInProgress.set(false)
                    runOnUiThread { if (streaming) setStatus("Camera error: ${exception.message}") }
                }
            })
    }

    private fun stopStreaming() {
        streaming = false
        pendingStart = false
        streamScheduler?.shutdownNow()
        streamScheduler = null
        window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        setStatus("Vision stopped. No frames are being sent.")
    }

    private fun setStatus(message: String) {
        if (::status.isInitialized) status.text = message
    }

    override fun onDestroy() {
        stopStreaming()
        cameraExecutor.shutdown()
        uploadExecutor.shutdown()
        super.onDestroy()
    }
}
