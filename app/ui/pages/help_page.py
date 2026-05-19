from PySide6.QtWidgets import QWidget, QVBoxLayout, QTextBrowser

class HelpPage(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        layout = QVBoxLayout(self)
        
        browser = QTextBrowser()
        browser.setOpenExternalLinks(True)
        
        help_html = """
        <h2>FreeSpeech Desktop Help</h2>
        <p>Welcome to FreeSpeech Desktop. This tool allows you to perform fast, offline speech-to-text transcriptions.</p>
        
        <h3>Prerequisites</h3>
        <ul>
            <li><b>ffmpeg</b>: This app requires ffmpeg installed on your system to convert audio formats. You can download it from <a href="https://ffmpeg.org/download.html">ffmpeg.org</a>. Make sure it's added to your system PATH.</li>
            <li><b>Internet</b>: Required <i>only</i> for the initial model download or when transcribing YouTube URLs.</li>
        </ul>
        
        <h3>Features</h3>
        <ul>
            <li><b>File Transcription</b>: Select any audio or video file to transcribe.</li>
            <li><b>Microphone</b>: Record your voice and transcribe it immediately.</li>
            <li><b>YouTube</b>: Paste a URL to download and transcribe public videos.</li>
        </ul>
        
        <h3>Models</h3>
        <p>The first time you select a model, it will be downloaded automatically (can be up to several GBs depending on the size).</p>
        <ul>
            <li><b>tiny / base</b>: Fast but less accurate. Good for clear English audio.</li>
            <li><b>small</b>: Good balance of speed and accuracy.</li>
            <li><b>medium / large-v3</b>: Very accurate but requires more RAM and processing time.</li>
        </ul>
        
        <h3>Troubleshooting</h3>
        <p>If you encounter issues, check the application logs located in the <code>logs/</code> folder next to the executable.</p>
        """
        browser.setHtml(help_html)
        layout.addWidget(browser)
