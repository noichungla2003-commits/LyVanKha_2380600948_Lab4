"""Three lab exercises in a single PyQt5 window."""
import hashlib
import sys
from pathlib import Path

from PyQt5.QtCore import QProcess, QProcessEnvironment
from PyQt5.QtWidgets import (
    QApplication, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
    QPushButton, QTabWidget, QVBoxLayout, QWidget,
)

from hash.md5_hash import md5

ROOT = Path(__file__).resolve().parent


def button(label, callback):
    control = QPushButton(label)
    control.clicked.connect(callback)
    return control


class Terminal(QWidget):
    def __init__(self, title, script, chat=False):
        super().__init__()
        self.script = ROOT / script
        self.process = QProcess(self)
        env = QProcessEnvironment.systemEnvironment()
        env.insert("PYTHONIOENCODING", "utf-8")
        self.process.setProcessEnvironment(env)
        self.process.setProcessChannelMode(QProcess.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.read_output)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.show_error)
        layout = QVBoxLayout(self)
        row = QHBoxLayout()
        layout.addLayout(row)
        row.addWidget(QLabel(title), 1)
        self.start_button = button("Start", self.start)
        self.stop_button = button("Stop", self.stop)
        row.addWidget(self.start_button)
        row.addWidget(self.stop_button)
        self.stop_button.setEnabled(False)
        self.log = QPlainTextEdit(readOnly=True)
        self.log.setMaximumBlockCount(500)
        layout.addWidget(self.log)
        if chat:
            self.entry = QLineEdit()
            self.entry.setPlaceholderText("Message · press Enter to send")
            self.entry.returnPressed.connect(self.send)
            actions = QHBoxLayout()
            actions.addWidget(self.entry)
            actions.addWidget(button("Send", self.send))
            layout.addLayout(actions)

    def start(self):
        self.log.clear()
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.process.start(sys.executable, ["-u", str(self.script)])

    def send(self):
        text = self.entry.text()
        if not text.strip():
            return
        if self.process.state() != QProcess.Running:
            self.log.appendPlainText("Start this client first.")
            return
        self.process.write((text + "\n").encode("utf-8"))
        self.log.appendPlainText("You: " + text)
        self.entry.clear()

    def read_output(self):
        data = bytes(self.process.readAllStandardOutput())
        self.log.appendPlainText(data.decode("utf-8", errors="replace").rstrip())

    def show_error(self, error):
        if error == QProcess.FailedToStart:
            self.log.appendPlainText(self.process.errorString())
            self.finished()

    def finished(self):
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)

    def stop(self):
        if self.process.state() != QProcess.NotRunning:
            self.process.kill()
            self.process.waitForFinished(1500)


def network_tab(chat):
    page = QWidget()
    grid = QGridLayout(page)
    if chat:
        grid.addWidget(QLabel("Start the server, then both clients. Wait for Connected."), 0, 0, 1, 2)
        grid.addWidget(Terminal("Chat server", "aes_rsa_socket/server.py"), 1, 0, 1, 2)
        for i, name in enumerate(("Client A", "Client B")):
            grid.addWidget(Terminal(name, "aes_rsa_socket/client.py", True), 2, i)
        grid.setRowStretch(2, 2)
    else:
        grid.addWidget(QLabel("Start the server. When Ready appears, start the client and compare fingerprints."), 0, 0)
        grid.addWidget(Terminal("DH server", "dh_key_pair/server.py"), 1, 0)
        grid.addWidget(Terminal("DH client", "dh_key_pair/client.py"), 2, 0)
    return page


class HashTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Input · UTF-8"))
        self.source = QPlainTextEdit()
        self.source.setPlaceholderText("Type or paste text here")
        layout.addWidget(self.source)
        layout.addWidget(button("Calculate all hashes", self.calculate))
        self.output = QPlainTextEdit(readOnly=True)
        layout.addWidget(self.output, 2)
        self.source.textChanged.connect(self.output.clear)

    def calculate(self):
        data = self.source.toPlainText().encode("utf-8")
        manual = md5(data)
        library = hashlib.md5(data).hexdigest()
        values = [
            ("MD5 · manual", manual), ("MD5 · hashlib", library),
            ("SHA-256", hashlib.sha256(data).hexdigest()),
            ("SHA3-256", hashlib.sha3_256(data).hexdigest()),
            ("BLAKE2b-512", hashlib.blake2b(data).hexdigest()),
        ]
        status = "MD5 values match" if manual == library else "MD5 mismatch"
        self.output.setPlainText(status + "\n\n" + "\n\n".join(
            f"{name}\n{value}" for name, value in values))


class Dashboard(QTabWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lab 04 · Network security")
        self.resize(980, 650)
        self.addTab(network_tab(True), "01    Encrypted chat")
        self.addTab(network_tab(False), "02    Diffie-Hellman")
        self.addTab(HashTab(), "03    Hash functions")

    def closeEvent(self, event):
        for terminal in self.findChildren(Terminal):
            terminal.stop()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget { background: #f1f5fa; color: #17314a; font: 11pt 'Segoe UI'; }
        QTabBar::tab { padding: 14px 22px; background: #dae5ef; }
        QTabBar::tab:selected { background: #183550; color: white; }
        QLineEdit, QPlainTextEdit { background: white; border: 1px solid #bfcedb;
            border-radius: 6px; padding: 10px; font: 11pt Consolas; }
        QPushButton { background: #08675f; color: white; padding: 8px 16px; border-radius: 5px; }
        QPushButton:hover { background: #07534c; }
        QPushButton:disabled { background: #d6e1ec; color: #526374; }
    """)
    window = Dashboard()
    window.show()
    sys.exit(app.exec_())
