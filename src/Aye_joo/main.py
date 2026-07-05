# =========================================
# Quran Emotion AI UI
# PySide6 Modern Persian Desktop UI
# =========================================
import os
import sys
import webbrowser
from PySide6.QtGui import QIcon
from PySide6.QtGui import QGuiApplication
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *
from PySide6.QtWidgets import QCheckBox
from PySide6.QtWidgets import QMessageBox
from backend.sentiment_analyzer import SentimentAnalyzerBackend
from PySide6.QtCore import QThread, Signal, QObject



import logging

logging.basicConfig(
    filename="app_log.txt",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("App started")

class AnalyzeWorker(QObject):
    finished = Signal(dict)

    def __init__(self, analyzer, text):
        super().__init__()
        self.analyzer = analyzer
        self.text = text

    def run(self):
            try:
                result = self.analyzer.analyze(self.text)
            except Exception as e:
                result = {"emotion": "error", "confidence": 0, "error": str(e)}
            self.finished.emit(result)


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)
# =========================================
# Animated Blob - Ultra Smooth Seamless Version
# =========================================

class AnimatedBlob(QWidget):

    def __init__(self, color, size, parent=None):
        super().__init__(parent)

        self.setAttribute(Qt.WA_TransparentForMouseEvents)  

        self.color = color
        self.resize(size, size)
        
        self.start_point = None
        self.end_point = None
        self.current_value = 0.0
        self.direction = 1  # 1 = forward, -1 = backward
        
        # زمان هر سیکل کامل (میلی‌ثانیه) - هرچه بیشتر، نرم‌تر
        self.cycle_duration = 20000  # 20 ثانیه برای یک رفت و برگشت کامل
        
        # محاسبه step size بر اساس duration
        self.step_size = 16 / self.cycle_duration  # 16ms = ~60 FPS
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.animate_step)
        self.timer.start(16)  # ~60 FPS برای نرمی بالا

    def set_cycle_duration(self, milliseconds):
        """تنظیم زمان هر سیکل کامل (رفتن و برگشتن) - عدد بیشتر = نرم‌تر"""
        self.cycle_duration = milliseconds
        self.step_size = 16 / self.cycle_duration

    def start_animation(self, start_pos, end_pos):
        self.start_point = QPoint(*start_pos)
        self.end_point = QPoint(*end_pos)
        self.current_value = 0.0
        self.direction = 1
        self.move(self.start_point)

    def animate_step(self):
        if self.start_point is None or self.end_point is None:
            return
        
        # تغییر مقدار - رفت و برگشت بدون توقف و بسیار نرم
        self.current_value += self.step_size * self.direction
        
        if self.current_value >= 1.0:
            self.current_value = 1.0
            self.direction = -1
        elif self.current_value <= 0.0:
            self.current_value = 0.0
            self.direction = 1
        
        # استفاده از easing cubic bezier برای نرمی بیشتر
        # easeInOutCubic - نرم‌ترین easing ممکن
        eased = self.current_value
        if self.current_value < 0.5:
            eased = 4 * self.current_value * self.current_value * self.current_value
        else:
            eased = 1 - pow(-2 * self.current_value + 2, 3) / 2
        
        x = self.start_point.x() + (self.end_point.x() - self.start_point.x()) * eased
        y = self.start_point.y() + (self.end_point.y() - self.start_point.y()) * eased
        
        self.move(int(x), int(y))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        gradient = QRadialGradient(
            self.width()/2,
            self.height()/2,
            self.width()/2
        )

        c = QColor(self.color)
        c.setAlpha(180)

        gradient.setColorAt(0, c)

        c2 = QColor(self.color)
        c2.setAlpha(0)

        gradient.setColorAt(1, c2)

        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)

        painter.drawEllipse(0, 0, self.width(), self.height())

# =========================================
# Glass Card
# =========================================

class GlassCard(QFrame):
    
    def __init__(self):
        super().__init__()

        self.setObjectName("glassCard")

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setOffset(0, 10)
        shadow.setColor(QColor(0, 0, 0, 80))

        self.setGraphicsEffect(shadow)


GLASS_BUTTON = """
    QPushButton{
        background: rgba(255,255,255,0.07);

        border: 1px solid rgba(255,255,255,0.08);

        border-radius: 22px;

        color: white;

        padding: 14px 24px;

        font-size: 17px;
        font-weight: bold;

        font-family: Vazirmatn;
    }

    QPushButton:hover{
        background: rgba(126,114,255,0.22);

        border: 1px solid rgba(126,114,255,0.45);
    }

    QPushButton:pressed{
        background: rgba(126,114,255,0.35);
    }
    """


# =========================================
# Message Box Helper
# =========================================

class SoftMessageBox:
    @staticmethod
    def show(parent, title, text, icon=QMessageBox.Information):
        msg = QMessageBox(parent)
        msg.setWindowTitle(title)
        msg.setText(text)
        msg.setIcon(icon)
        
        msg.setStyleSheet("""
            QMessageBox{
                background:#151726;
                border-radius:20px;
            }
            QLabel{
                color:white;
                font-size:16px;
                min-width:350px;
                padding:10px;
            }
            QPushButton{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #7E72FF, stop:1 #5E72EB);
                border:none;
                border-radius:14px;
                padding:10px 25px;
                color:white;
                font-size:15px;
                font-weight:bold;
                min-width:80px;
            }
            QPushButton:hover{
                background:#8E82FF;
            }
            QMessageBox QPushButton:focus {
                outline:none;
            }
        """)
        
        return msg.exec()



# =========================================
# Welcome Screen
# =========================================

class WelcomeScreen(QWidget):

    start_clicked = Signal()

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("آیه جو")
        title.setAlignment(Qt.AlignCenter)

        title.setStyleSheet("""
            font-size: 42px;
            font-weight: bold;
            color: #F5E6D3;
            font-family: Vazirmatn;
        """)

        subtitle = QLabel(
            "احساساتت را بنویس\n"
            "و آرامش را در آیات پیدا کن"
        )

        subtitle.setAlignment(Qt.AlignCenter)

        subtitle.setStyleSheet("""
            font-size: 18px;
            color: rgba(255,255,255,0.75);
            line-height: 32px;
            font-family: Vazirmatn;
        """)

        

        btn = QPushButton("شروع")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedSize(220, 60)

        btn.setStyleSheet("""
            QPushButton{
            background: rgba(255,255,255,0.07);

            border: 1px solid rgba(255,255,255,0.08);

            border-radius: 22px;

            color: white;

            padding: 14px 24px;

            font-size: 17px;
            font-weight: bold;

            font-family: Vazirmatn;
            outline: none;
        }

        QPushButton:hover{
            background: rgba(126,114,255,0.22);

            border: 1px solid rgba(126,114,255,0.45);
        }

        QPushButton:pressed{
            background: rgba(126,114,255,0.35);
        }
        """)

        btn.clicked.connect(self.test_click)

        layout.addStretch()
        layout.addWidget(title)
        layout.addSpacing(20)
        layout.addWidget(subtitle)
        layout.addSpacing(50)
        layout.addWidget(btn, alignment=Qt.AlignCenter)
        layout.addStretch()
        

    def test_click(self):
        print("✅ Start button clicked")
        self.start_clicked.emit()


# =========================================
# Input Screen - Improved
# =========================================

class InputScreen(QWidget):
    
    analyze_clicked = Signal(str)
    back_clicked = Signal()
    def __init__(self):
        super().__init__()

        root = QVBoxLayout(self)
        root.setContentsMargins(120, 70, 120, 70)

        # Title - Centered
        title = QLabel("احساست را بنویس")
        title.setAlignment(Qt.AlignCenter)  # Centered

        title.setStyleSheet("""
            font-size: 34px;
            font-weight: bold;
            color: #F5E6D3;
            font-family: Vazirmatn;
        """)
        # =====================================
        # Hint
        # =====================================

        hint = QLabel(
            "سعی کن احساس خودت را به شکل جمله کامل بنویسی.\n"
            "مثال: «امروز خیلی خسته‌ام و حوصله کاری را ندارم"
        )

        hint.setAlignment(Qt.AlignCenter)

        hint.setStyleSheet("""
            font-size: 18px;
            color: rgba(255,255,255,0.55);
            line-height: 34px;
        """)

        # Text Input with RTL support
        self.input = QTextEdit()
        self.input.setMinimumHeight(260)
        
        # Set layout direction to RTL for Persian text
        self.input.setLayoutDirection(Qt.RightToLeft)


        # راست چین شدن متن و placeholder
        self.input.setAlignment(Qt.AlignRight)
        
        self.input.document().setDefaultTextOption(
            QTextOption(Qt.AlignRight)
        )
        self.input.setStyleSheet("""
            QTextEdit{
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 28px;
                padding: 25px;
                color: white;
                font-size: 20px;
                font-family: Vazirmatn;
                selection-background-color: #7E72FF;
            }
            QTextEdit:focus{
                border: 1px solid #7E72FF;
            }
        """)

        # Analyze Button
        
        self.analyze_btn = QPushButton("تحلیل احساس")
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setFixedHeight(60)
        self.analyze_btn.setCursor(Qt.PointingHandCursor)

        self.analyze_btn.setStyleSheet("""
            QPushButton{
            background: rgba(255,255,255,0.07);

            border: 1px solid rgba(255,255,255,0.08);

            border-radius: 22px;

            color: white;

            padding: 14px 24px;

            font-size: 17px;
            font-weight: bold;

            font-family: Vazirmatn;
            outline: none;
        }

        QPushButton:hover{
            background: rgba(126,114,255,0.22);

            border: 1px solid rgba(126,114,255,0.45);
        }

        QPushButton:pressed{
            background: rgba(126,114,255,0.35);
        }
        """)
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(35)
        glow.setOffset(0, 0)
        glow.setColor(QColor(126,114,255,140))

        self.analyze_btn.setGraphicsEffect(glow)
        self.analyze_btn.clicked.connect(self.emit_analysis)

        # Layout
        root.addWidget(title)
        root.addWidget(hint)
        root.addSpacing(30)
        root.addWidget(self.input)
        

        # Sample prompts - RTL friendly
        samples_layout = QHBoxLayout()
        samples_layout.setAlignment(Qt.AlignCenter)

        sample_texts = [
            "حس می‌کنم خیلی تنهام",
            "امروز بهترین روز زندگیم بود",
            "از آینده می‌ترسم",
            "خیلی خسته‌ام",
            "فکر کنم عاشق شدم"
        ]

        for text in sample_texts:
            btn = QPushButton(text)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton{
                    background: rgba(255,255,255,0.06);
                    border: 1px solid rgba(255,255,255,0.08);
                    border-radius: 18px;
                    padding: 10px 18px;
                    color: #E8E8F0;
                    font-size: 15px;
                    font-family: Vazirmatn;
                    
                }
                QPushButton:hover{
                    background: rgba(126,114,255,0.22);
                    border: 1px solid #7E72FF;
                }
            """)
            btn.clicked.connect(lambda checked=False, t=text: self.input.setText(t))
            samples_layout.addWidget(btn)

        root.addSpacing(15)
        root.addLayout(samples_layout)
        root.addSpacing(30)
        root.addSpacing(30)

        # =====================================
        # Bottom Buttons
        # =====================================

        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(14)

        # Back Button
        self.back_btn = QPushButton("←")
        self.back_btn.setFixedSize(60, 60)
        self.back_btn.setCursor(Qt.PointingHandCursor)

        self.back_btn.setStyleSheet("""
            QPushButton{
                background: rgba(255,255,255,0.07);
                border: 1px solid rgba(255,255,255,0.08);
                border-radius: 18px;
                color: white;
                font-size: 24px;
                font-weight: bold;
                outline:none;
            }

            QPushButton:hover{
                background: rgba(255,255,255,0.12);
                border: 1px solid rgba(255,255,255,0.16);
            }

            QPushButton:pressed{
                background: rgba(255,255,255,0.18);
            }
        """)
        self.back_btn.clicked.connect(
            lambda: self.back_clicked.emit()
        )
        # Analyze button expands
        bottom_layout.addWidget(self.back_btn)
        bottom_layout.addWidget(self.analyze_btn)

        root.addLayout(bottom_layout)

  
    def emit_analysis(self):

        text = self.input.toPlainText().strip()

        clean_text = text.replace(" ", "").replace("\n", "")

        # =========================
        # Validation
        # =========================

        if len(clean_text) < 4:

            SoftMessageBox.show(
                self,
                "متن نامعتبر",
                "لطفاً احساس خود را کامل‌تر بنویسید."
            )

            return

        words = text.split()

        if len(words) < 2:

            SoftMessageBox.show(
                self,
                "متن نامعتبر",
                "لطفاً احساس خود را به صورت جمله وارد کنید."
            )

            return

        # =========================
        # Start Analysis
        # =========================

        self.analyze_clicked.emit(text)




# =========================================
# Loading Screen
# =========================================

class LoadingScreen(QWidget):

    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        self.label = QLabel("در حال تحلیل احساسات...")
        self.label.setAlignment(Qt.AlignCenter)

        self.label.setStyleSheet("""
            font-size: 28px;
            color: #F5E6D3;
            font-weight: bold;
            font-family: Vazirmatn;
        """)

        self.loader = QLabel("◌")
        self.loader.setAlignment(Qt.AlignCenter)

        self.loader.setStyleSheet("""
            font-size: 72px;
            color: #8A7CFF;
        """)

        # Add loading animation
        self.loader_anim = QVariantAnimation()

        self.loader_anim.setDuration(600)
        self.loader_anim.setLoopCount(-1)
        self.loader_anim.valueChanged.connect(self.update_loader)
        self.loader_anim.start()

        layout.addWidget(self.loader)
        layout.addSpacing(20)
        layout.addWidget(self.label)

    def update_loader(self, value):
        frames = ["◌", "◍", "◎", "◉", "●"]
        index = int(value * (len(frames) - 1))
        self.loader.setText(frames[index])


# =========================================
# Result Screen
# =========================================

class ResultScreen(QWidget):
    
    back_clicked = Signal()
    
    def __init__(self):
        super().__init__()

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(60, 35, 60, 35)

        self.card = GlassCard()
        card_layout = QVBoxLayout(self.card)
        card_layout.setSpacing(14)

        # Emotion
        self.emotion = QLabel()
        self.emotion.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #F5E6D3;
            font-family: Vazirmatn;
        """)

        # Confidence
        self.confidence = QLabel()
        self.confidence.setStyleSheet("""
            font-size: 16px;
            color: #A9A9C8;
            font-family: Vazirmatn;
        """)

        # Emotion Scores
        self.scores_label = QLabel()
        self.scores_label.setWordWrap(True)
        self.scores_label.setStyleSheet("""
            font-size: 15px;
            color: #D8D8E8;
            line-height: 24px;
            background: rgba(255,255,255,0.03);
            border-radius: 14px;
            padding: 12px 16px;
            font-family: Vazirmatn;
        """)

        # Verse title
        verse_title = QLabel("آیه پیشنهادی")
        verse_title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #D7B98E;
            font-family: Vazirmatn;
        """)

        # Verse Arabic
        self.verse = QLabel()
        self.verse.setWordWrap(True)
        self.verse.setAlignment(Qt.AlignCenter)
        self.verse.setStyleSheet("""
            font-size: 22px;
            line-height: 38px;
            color: #F5E6D3;
            padding: 14px;
            background: rgba(126,114,255,0.08);
            border-radius: 20px;
            font-family: "Noto Naskh Arabic", Vazirmatn;
        """)

        # Description
        self.description = QLabel()
        self.description.setWordWrap(True)
        self.description.setStyleSheet("""
            font-size: 15px;
            color: #CFCFE6;
            line-height: 28px;
            font-family: Vazirmatn;
        """)
        self.description.setAlignment(Qt.AlignCenter)
        
        # Buttons
        btn_layout = QHBoxLayout()

        self.back_btn = QPushButton("بازگشت")
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.setStyleSheet("""
            QPushButton{
            background: rgba(255,255,255,0.07);

            border: 1px solid rgba(255,255,255,0.08);

            border-radius: 22px;

            color: white;

            padding: 14px 24px;

            font-size: 17px;
            font-weight: bold;

            font-family: Vazirmatn;
            outline: none;
        }

        QPushButton:hover{
            background: rgba(126,114,255,0.22);

            border: 1px solid rgba(126,114,255,0.45);
        }

        QPushButton:pressed{
            background: rgba(126,114,255,0.35);
        }
        """)

        self.back_btn.clicked.connect(lambda: self.back_clicked.emit())

        self.share_btn = QPushButton("اشتراک گذاری در ایتا")
        self.share_btn.setCursor(Qt.PointingHandCursor)
        self.share_btn.setStyleSheet("""
        QPushButton{
            background: rgba(215,185,142,0.14);

            border: 1px solid rgba(215,185,142,0.25);

            border-radius: 22px;

            color: #F3DEC2;

            padding: 14px 24px;

            font-size: 17px;
            font-weight: bold;

            font-family: Vazirmatn;

            outline: none;
        }

        QPushButton:hover{
            background: rgba(215,185,142,0.24);
        }

        QPushButton:pressed{
            background: rgba(215,185,142,0.34);
        }
        """)
        self.share_btn.clicked.connect(self.share_to_eitaa)

        btn_layout.addWidget(self.back_btn)
        btn_layout.addWidget(self.share_btn)

        # Add widgets
        card_layout.addWidget(self.emotion)
        card_layout.addWidget(self.confidence)
        card_layout.addWidget(self.scores_label)
        card_layout.addSpacing(10)
        card_layout.addWidget(verse_title)
        card_layout.addWidget(self.verse)
        card_layout.addSpacing(10)
        card_layout.addWidget(self.description)
        card_layout.addSpacing(20)
        card_layout.addLayout(btn_layout)

        self.layout.addWidget(self.card)

    def set_result(self, result):
    
        
        # گرفتن امن داده‌ها
        emotion = result.get('emotion', 'نامشخص')
        confidence = result.get('confidence', 0)
        icon = result.get('icon', '🤲')

        verse_arabic = result.get('verse_arabic', '')
        verse_translation = result.get(
            'verse_translation',
            'خداوند هیچکس را بیش از توانش تکلیف نمی‌کند'
        )

        surah = result.get('surah', '')
        ayah = result.get('ayah', '')
        translator = result.get('translator', '')

        scores = result.get('scores', {})

        # Emotion
        self.emotion.setText(
            f"{icon}  احساس غالب: {emotion}"
        )

        self.confidence.setText(
            f"درصد اطمینان: {confidence}%"
        )

        # Emotion scores
        scores_text = ""

        if scores:

            sorted_scores = sorted(
                scores.items(),
                key=lambda x: x[1],
                reverse=True
            )

            for emotion_name, score in sorted_scores[:5]:

                if score > 0:

                    scores_text += (
                        f"{emotion_name} : {score}%\n"
                    )

        self.scores_label.setText(scores_text)

        # Verse
        self.verse.setText(verse_arabic)

        self.description.setText(
            f"""
        

        {verse_translation}

        سوره {surah} - آیه {ayah}
        ترجمه: {translator}
        """
        )


        # Share text
        share_scores = ""

        if scores:

            sorted_scores = sorted(
                scores.items(),
                key=lambda x: x[1],
                reverse=True
            )

            for emotion_name, score in sorted_scores:

                if score > 0:

                    share_scores += (
                        f"• {emotion_name}: {score}%\n"
                    )

        self.current_share_text = f"""
        

        ✨ نتیجه تحلیل احساسات

        🧠 احساس غالب:
        {emotion}

        📊 درصد اطمینان:
        {confidence}%

        📈 جزئیات احساسات:
        {share_scores}

        🌱 آیه:
        {verse_arabic}

        🟢 ترجمه:
        {verse_translation}

        📚 {surah} - آیه {ayah}
        🎙️ مترجم: {translator}

        🕌 نشانه‌یار - همراه آرامش‌بخش قرآنی
        #قرآن #هوش_مصنوعی #احساسات
        """

    def share_to_eitaa(self):
        clipboard = QGuiApplication.clipboard()
        clipboard.setText(self.current_share_text)
        
        SoftMessageBox.show(self, "اشتراک گذاری", "متن در کلیپ‌بورد کپی شد ")
        webbrowser.open("https://web.eitaa.com/")


# =========================================
# Main Window
# =========================================

class MainWindow(QMainWindow):
    
    def __init__(self):
        super().__init__()


        
        self.analyzer = None
        self.setWindowIcon(QIcon(resource_path("icon")))
        self.setWindowTitle("آیه‌ جو")
        self.resize(1450, 900)
        self.setLayoutDirection(Qt.RightToLeft)

        
        
        # Central
        container = QWidget()
        self.setCentralWidget(container)
        
        self.stack = QStackedWidget(container)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stack)

        # Screens
        self.welcome = WelcomeScreen()
        self.input_screen = InputScreen()
        self.loading = LoadingScreen()
        self.result = ResultScreen()

        self.stack.addWidget(self.welcome)
        self.stack.addWidget(self.input_screen)
        self.stack.addWidget(self.loading)
        self.stack.addWidget(self.result)

        self.stack.setCurrentIndex(0)

        # Signals
        self.welcome.start_clicked.connect(self.go_to_input)
        self.input_screen.analyze_clicked.connect(self.start_analysis)
        self.result.back_clicked.connect(lambda: self.switch_screen(1))
        self.input_screen.back_clicked.connect(lambda: self.switch_screen(0))
        
        

        # Background blobs - seamless
        self.blob1 = AnimatedBlob("#7E72FF", 700, container)
        self.blob1.start_animation((50, 80), (250, 180))

        self.blob2 = AnimatedBlob("#5E72EB", 600, container)
        self.blob2.start_animation((900, 500), (700, 300))

        self.blob3 = AnimatedBlob("#D7B98E", 500, container)
        self.blob3.start_animation((1100, 120), (950, 250))

        # Theme
        self.setStyleSheet("""
            QMainWindow {
                background: #050505;
            }

            QWidget {
                color: white;
                font-family: Vazirmatn;
            }

            #glassCard {
                background: rgba(14, 18, 30, 0.72);
                border-radius: 34px;

                border: 1px solid rgba(255,255,255,0.05);
            }
        """)



    def switch_screen(self, index):
        print(f"✅ Switching to screen {index}")
        self.stack.setCurrentIndex(index)

    def start_analysis(self, text):
        print("✅ Analysis started")
        self.switch_screen(2)

            

        # ساخت analyzer فقط یک بار
        if self.analyzer is None:
            self.analyzer = SentimentAnalyzerBackend()

        # ساخت Thread
        self.thread = QThread()
        self.worker = AnalyzeWorker(self.analyzer, text)

        self.worker.moveToThread(self.thread)

        # وقتی thread شروع شد
        self.thread.started.connect(self.worker.run)

        # وقتی کار تموم شد
        self.worker.finished.connect(self.on_result_ready)

        # بستن thread بعد از پایان
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        # شروع اجرا
        self.thread.start()


    def go_to_input(self):
        print("✅ Signal received in MainWindow")
        self.switch_screen(1)

    def show_result(self, text):
        if self.analyzer is None:
            self.analyzer = SentimentAnalyzerBackend()
        result = self.analyzer.analyze(text)
        self.result.set_result(result)
        self.switch_screen(3)

    def on_result_ready(self, result):
        self.result.set_result(result)
        self.switch_screen(3)

# =========================================
# Run
# =========================================

if __name__ == "__main__":
    
    app = QApplication(sys.argv)
    # Load Vazirmatn font
    try:
        

        font_id = QFontDatabase.addApplicationFont(
            resource_path("fonts/Vazirmatn.ttf")
        )
        if font_id != -1:
            font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
            font = QFont(font_family)
        else:
            font = QFont("Vazirmatn")
    except:
        font = QFont("Vazirmatn")
    
    font.setPointSize(11)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())
