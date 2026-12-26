"""Bilingual launcher and installer."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import traceback

from PySide6.QtCore import QStandardPaths, Qt, QThread, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QApplication, QButtonGroup, QFileDialog, QFrame, QHBoxLayout, QLabel,
                               QLineEdit, QPlainTextEdit, QPushButton, QVBoxLayout)

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from target import BIN, CTR, RECOMP, ROOT, native
from desktop import shell
from pipeline import GAMES, Text, destination, setup, inspect_rom
from notice import Notice
from theme import STYLE, Banner, ActionButton, Board, FieldIcon, Panel, ShortcutBox

READY = Text(*shell.READY)
ACTIONS = {
    "ready": Text("Install game", "安装游戏"),
    "busy": Text("Installing…", "正在安装…"),
    "failed": Text("Try again", "重试安装"),
    "done": Text("Play game", "启动游戏"),
}


def create_shortcut(out, desktop):
    if not desktop.is_absolute() or not desktop.is_dir():
        raise OSError(f"Desktop unavailable: {desktop}")
    exe = out / native.APP
    if not exe.is_file():
        raise FileNotFoundError(exe)
    region = "jpn" if (out / native.module("jpn")).is_file() else "usa"
    return shell.shortcut(exe, desktop, region)


def label(name):
    widget = QLabel()
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setObjectName(name)
    return widget


def error_text(exc):
    if exc.args and isinstance(exc.args[0], Text):
        return exc.args[0]
    reason = str(exc) or type(exc).__name__
    return Text(f"Setup failed. {reason}", f"安装失败，请查看日志。{reason}")


class Worker(QThread):
    progress = Signal(int, object)
    line = Signal(str)

    def __init__(self, rom, out):
        super().__init__()
        self.rom, self.out = rom, out
        self.error = None

    def run(self):
        try:
            setup(self.rom, self.out, self.progress.emit, self.line.emit)
        except (Exception, SystemExit) as exc:
            self.error = error_text(exc)
            self.line.emit(traceback.format_exc())


class Window(QFrame):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon(str(ROOT / "src/app/SOS-TOT.ico")))
        self.setObjectName("window")
        self.setFixedWidth(798)
        self.worker = None
        self.state = "ready"
        self.issue = native.tool_issue("module")
        self.message = READY
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.banner = Banner()
        layout.addWidget(self.banner)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setFixedHeight(self.banner.height())
        self.log.setMaximumBlockCount(2500)
        self.log.hide()
        layout.addWidget(self.log)
        self.board = Board()
        layout.addWidget(self.board)
        board = QVBoxLayout(self.board)
        board.setContentsMargins(19, 14, 19, 11)
        board.setSpacing(6)
        card = Panel()
        board.addWidget(card)
        form = QVBoxLayout(card)
        form.setContentsMargins(25, 16, 25, 19)
        form.setSpacing(7)
        header = QHBoxLayout()
        header.setSpacing(9)
        icon = QLabel()
        icon.setPixmap(self.windowIcon().pixmap(34, 34))
        header.addWidget(icon)
        self.brand = label("brand")
        header.addWidget(self.brand, 1)
        langs = QFrame()
        langs.setObjectName("languages")
        buttons = QHBoxLayout(langs)
        buttons.setContentsMargins(3, 3, 3, 3)
        buttons.setSpacing(0)
        header.addWidget(langs)
        form.addLayout(header)
        rule = QFrame()
        rule.setFixedHeight(1)
        rule.setStyleSheet("background: #e6d0a4;")
        form.addWidget(rule)
        self.languages = QButtonGroup(self)
        for i, name in enumerate(("English", "简体中文")):
            button = QPushButton(name)
            button.setObjectName("lang")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            self.languages.addButton(button, i)
            button.setFixedHeight(26)
            buttons.addWidget(button)
        self.languages.button(0).setChecked(True)
        self.languages.idClicked.connect(self.translate)
        self.paths, self.buttons, self.labels = [], [], []
        for i in range(2):
            if i:
                form.addSpacing(5)
            caption = label("field")
            self.labels.append(caption)
            captions = QHBoxLayout()
            captions.addWidget(FieldIcon(i == 1))
            captions.addWidget(caption, 1)
            if i == 0:
                self.edition = label("edition")
                captions.addWidget(self.edition)
            form.addLayout(captions)
            row = QHBoxLayout()
            row.setSpacing(10)
            field = QLineEdit()
            field.setFixedHeight(41)
            field.textChanged.connect(field.setToolTip)
            self.paths.append(field)
            row.addWidget(field, 1)
            button = ActionButton()
            button.clicked.connect(lambda checked=False, index=i: self.browse(index))
            self.buttons.append(button)
            row.addWidget(button)
            form.addLayout(row)
        self.paths[1].setText(str(GAMES))
        for field in self.paths:
            field.textChanged.connect(self.reset_action)
        self.hint = label("hint")
        self.hint.setWordWrap(True)
        options = QHBoxLayout()
        options.addWidget(self.hint, 1)
        self.shortcut = ShortcutBox()
        self.shortcut.setChecked(True)
        options.addWidget(self.shortcut)
        form.addLayout(options)
        form.addSpacing(2)
        self.notice = Notice()
        form.addWidget(self.notice)
        footer = QHBoxLayout()
        footer.addWidget(self.notice.status, 1)
        self.details = QPushButton()
        self.details.setCheckable(True)
        self.details.toggled.connect(self.toggle_log)
        footer.addWidget(self.details)
        self.copy = QPushButton()
        self.copy.clicked.connect(lambda: QApplication.clipboard().setText(self.log.toPlainText()))
        self.copy.hide()
        footer.addWidget(self.copy)
        self.folder = QPushButton()
        self.folder.clicked.connect(lambda: self.open_result(False))
        footer.addWidget(self.folder)
        form.addLayout(footer)
        self.action = ActionButton(primary=True)
        self.action.clicked.connect(self.start)
        board.addWidget(self.action, 0, Qt.AlignmentFlag.AlignHCenter)
        self.translate()
        self.adjustSize()

    def t(self, en, zh):
        return zh if self.languages.checkedId() else en

    def translate(self):
        self.brand.setText(self.t("Trio of Towns Setup", "牧场物语 · 三个村庄的重要伙伴"))
        self.setWindowTitle(self.t("SOS-TOT Setup", "SOS-TOT 游戏安装器"))
        self.edition.setText(self.t("BB3E USA  ·  BB3J JPN  /  ", "BB3E 美版  ·  BB3J 日版  /  ") + native.LABEL)
        self.labels[0].setText(self.t("Cartridge image", "卡带镜像"))
        self.labels[1].setText(self.t("Install location", "安装位置"))
        self.shortcut.setText(self.t("Create desktop shortcut", "创建桌面快捷方式"))
        self.paths[0].setPlaceholderText(self.t("Choose a decrypted .cci or .3ds file", "选择已解密的 .cci 或 .3ds 文件"))
        self.paths[1].setPlaceholderText(self.t("Choose a game folder", "选择游戏目录"))
        for field, button, caption in zip(self.paths, self.buttons, self.labels):
            field.setAccessibleName(caption.text())
            button.setText(self.t("Browse", "浏览"))
            button.setAccessibleName(button.text() + " " + caption.text())
        self.copy.setText(self.t("Copy log", "复制日志"))
        self.folder.setText(self.t("Open folder", "打开游戏目录"))
        self.toggle_log(self.details.isChecked())
        self.refresh()

    def refresh(self):
        self.hint.setText(self.t("Choose an empty folder or an existing SOS-TOT installation.",
                                 "请选择空目录或已有的 SOS-TOT 安装目录。"))
        if Path(self.paths[1].text().strip().strip('"')) == GAMES and not (GAMES / native.APP).is_file():
            try:
                region = inspect_rom(Path(self.paths[0].text().strip().strip('"')))
                self.hint.setText(self.t("Game folder   ", "游戏目录   ") + str(destination(GAMES, region)))
            except (ValueError, OSError):
                self.hint.setText(self.t("USA and Japan use separate folders.", "美版和日版将分别安装到独立子目录。"))
        self.action.setText(self.t("Check again", "重新检测") if self.issue else self.t(*ACTIONS[self.state]))
        self.shortcut.setEnabled(self.state in ("ready", "failed"))
        self.folder.setVisible(self.state == "done")
        self.notice.refresh(self.t, self.state, self.message, self.issue)
        # Keep the lower controls accessible on smaller desktop work areas.
        available = self.screen().availableGeometry().height() - 48
        artwork_height = max(146, min(264, available - 432))
        self.banner.setFixedHeight(artwork_height)
        self.log.setFixedHeight(artwork_height)

    def toggle_log(self, visible):
        self.banner.setVisible(not visible)
        self.log.setVisible(visible)
        self.copy.setVisible(visible)
        self.details.setText(self.t("Hide log", "收起日志") if visible else self.t("Show log", "查看日志"))

    def browse(self, index):
        if index:
            path = QFileDialog.getExistingDirectory(self, self.labels[1].text(), self.paths[1].text())
        else:
            path = QFileDialog.getOpenFileName(self, self.labels[0].text(), "",
                                                self.t("Cartridge", "卡带镜像") + " (*.cci *.3ds)")[0]
        if path:
            self.paths[index].setText(str(Path(path)))

    def reset_action(self):
        self.state = "ready"
        self.update_progress(0, READY)

    def update_progress(self, value, message):
        self.message = message
        self.notice.bar.setValue(value)
        self.refresh()

    def open_result(self, play):
        out = self.worker.out
        try:
            shell.open_result(out, play)
        except OSError as exc:
            self.notice.status.setText(self.t("Could not open game folder or application. ", "无法打开游戏目录或程序。") + str(exc))

    def start(self):
        if self.state == "done":
            self.open_result(True)
            return
        self.log.clear()
        if self.issue:
            self.issue = native.tool_issue("module")
            self.state = "failed" if self.issue else "ready"
            self.update_progress(0, READY)
            return
        values = [x.text().strip().strip('"') for x in self.paths]
        if not all(values):
            self.message = Text("Select a cartridge and an install location.", "请填写卡带镜像和安装位置。")
            self.refresh()
            return
        try:
            rom, folder = [Path(x).expanduser().resolve() for x in values]
            out = destination(folder, inspect_rom(rom))
        except (RuntimeError, OSError, ValueError) as exc:
            self.state = "failed"
            self.message = error_text(exc)
            self.log.appendPlainText(traceback.format_exc())
            self.details.setChecked(True)
            self.refresh()
            return
        self.log.appendPlainText(f"ROM: {rom}\nOutput: {out}")
        for item in [*self.paths, *self.buttons, self.action]:
            item.setEnabled(False)
        self.state = "busy"
        self.refresh()
        self.worker = Worker(rom, out)
        self.worker.progress.connect(self.update_progress)
        self.worker.line.connect(self.log.appendPlainText)
        self.worker.finished.connect(self.finish)
        self.worker.start()

    def finish(self):
        for item in [*self.paths, *self.buttons, self.action]:
            item.setEnabled(True)
        if self.worker.error:
            self.state = "failed"
            self.message = self.worker.error
            self.details.setChecked(True)
        else:
            self.state = "done"
            if self.shortcut.isChecked():
                try:
                    desktop = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DesktopLocation)
                    link = create_shortcut(self.worker.out, Path(desktop))
                    self.log.appendPlainText(f"Desktop shortcut: {link}")
                except OSError:
                    self.message = Text("Game installed, but the desktop shortcut could not be created. See the log.",
                                        "游戏已安装，但桌面快捷方式创建失败。请查看日志。")
                    self.log.appendPlainText(traceback.format_exc())
                    self.details.setChecked(True)
        self.refresh()

    def closeEvent(self, event):
        if self.state == "busy":
            self.notice.status.setText(self.t("Wait for setup to finish before closing.", "请等待本次安装结束后再关闭。"))
            event.ignore()


def self_test(window, log):
    def check(name, actual, expected):
        log(f"{name}: {actual!r}")
        if actual != expected:
            raise AssertionError(f"{name}: expected {expected!r}, got {actual!r}")


    for tool in (CTR, RECOMP):
        check(f"{tool.name} executable", os.access(tool, os.X_OK), True)
    window.ensurePolished()
    window.layout().activate()
    check("Window rendered", not window.grab().isNull(), True)
    check("Banner loaded", not window.banner.art.isNull(), True)
    check("Wood loaded", not window.board.art.isNull(), True)
    if os.environ.get("SOS_SETUP_PREVIEW"):
        window.grab().save(os.environ["SOS_SETUP_PREVIEW"])
    check("Default folder", window.paths[1].text(), str(GAMES))
    check("Default language", window.languages.checkedId(), 0)
    check("Shortcut enabled", window.shortcut.isChecked(), True)
    check("English install label", window.action.text(), "Check again" if window.issue else "Install game")
    window.shortcut.click()
    window.languages.button(1).click()

    check("Shortcut choice preserved", window.shortcut.isChecked(), False)
    check("Chinese shortcut label", window.shortcut.text(), "创建桌面快捷方式")
    check("Chinese install label", window.action.text(), "重新检测" if window.issue else "安装游戏")

    window.languages.button(0).click()
    check("English shortcut label", window.shortcut.text(), "Create desktop shortcut")
    with TemporaryDirectory() as temp:
        out = BIN
        expected = out / native.APP
        log(f"Creating shortcut for {expected}")
        link = create_shortcut(out, Path(temp))
        shell.verify_shortcut(link, expected)


def main():
    testing = sys.argv[1:] == ["--self-test"]

    def log(message):
        # The windowed PyInstaller executable has no stdout or stderr.
        if testing and os.environ.get("SOS_TOT_SELF_TEST_LOG"):
            with Path(os.environ["SOS_TOT_SELF_TEST_LOG"]).open("a", encoding="utf-8") as report:
                print(message, file=report)
        elif sys.stderr:
            print(message, file=sys.stderr)

    try:
        if testing:
            log(f"Initializing Qt with Python {sys.version}")
        app = QApplication(sys.argv)
        app.setStyle("Fusion")
        app.setStyleSheet(STYLE)
        window = Window()
        if testing:
            self_test(window, log)
            return 0
        window.show()
        return app.exec()
    except Exception:
        if not testing:
            raise
        log(traceback.format_exc())
        return 1


if __name__ == "__main__":
    sys.exit(main())
