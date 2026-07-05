import random
import re
from PerSent import SentimentAnalyzer
from backend.text_processor import TextProcessor
from data.emotion_phrases import EMOTION_PHRASES
from rapidfuzz import fuzz
from data.quran_verses import QURAN_VERSES


class SentimentAnalyzerBackend:

   
        
    @staticmethod
    def _normalize_scores(scores_dict):
        """نرمالایز کردن scores به 100"""
        if not scores_dict:
            return {}
        
        total = sum(scores_dict.values())
        if total == 0:
            return {k: 0 for k in scores_dict}
        
        normalized = {}
        for key, value in scores_dict.items():
            percent = (value / total) * 100
            normalized[key] = min(100, max(0, int(percent)))
        
        return normalized
    
    @staticmethod
    def _normalize_confidence(confidence):
        """محدود کردن confidence بین 0 تا 100"""
        if confidence > 100:
            return 100
        if confidence < 0:
            return 0
        return int(confidence)

    def __init__(self):

        self.processor = TextProcessor()

        self.persent = None
        self.persent_loaded = False


        # =========================================
        # شدت احساس
        # =========================================

        self.intensity_words = {
            'خیلی': 1.3,
            'شدیدا': 1.5,
            'واقعا': 1.2,
            'بشدت': 1.4,
            'کاملا': 1.3,
            'دیگه': 1.2,
            'اصلا': 1.1,
            'بیش از حد': 1.5,
        }

        # =========================================
        # کلمات منفی ساز
        # =========================================

        self.negation_words = [
            'نمی',
            'نه',
            'نیست',
            'نبود',
            'ندارم',
            'نشد',
            'هرگز',
            'هیچ'
        ]

        # =========================================
        # Semantic Patterns
        # =========================================

        self.semantic_patterns = [

            # ========= افسردگی =========

            {
                "emotion": "افسردگی",
                "weight": 40,
                "patterns": [
                    "از زندگی خسته ام",
                    "دیگه نمیخوام ادامه بدم",
                    "هیچ انگیزه ای ندارم",
                    "دلم میخواد نباشم",
                    "کاش به دنیا نمیومدم",
                    "هیچ دلیلی برای ادامه ندارم",
                    "بیدار شدن عذابه",
                    "دیگه نمیخوام زندگی کنم",
                    "هیچی خوشحالم نمیکنه",
                    "از همه چی بریدم",
                    "میخوام بمیرم",
                    "کاش بمیرم"
                ]
            },

            # ========= شادی =========

            {
                "emotion": "شادی",
                "weight": 32,
                "patterns": [
                    "قبول شدم",
                    "استخدام شدم",
                    "به آرزوم رسیدم",
                    "خیلی خوشحالم",
                    "امروز بهترین روز زندگیمه",
                    "بالاخره موفق شدم",
                    "حالم عالیه",
                    "از خوشحالی گریه کردم",
                    "رویاهام واقعی شدن",
                    "اولین حقوقمو گرفتم"
                ]
            },

            # ========= غم =========

            {
                "emotion": "غم",
                "weight": 30,
                "patterns": [
                    "دلم گرفته",
                    "خیلی ناراحتم",
                    "هیچکس منو نمیفهمه",
                    "احساس تنهایی میکنم",
                    "همه ولم کردن",
                    "اشکم دراومد",
                    "دلم شکست",
                    "دیگه کسیو ندارم",
                    "خیلی دلتنگم",
                    "همه چی تموم شد"
                ]
            },

            # ========= خشم =========

            {
                "emotion": "خشم",
                "weight": 30,
                "patterns": [
                    "خیلی عصبانی ام",
                    "دلم میخواد داد بزنم",
                    "حقمو خوردن",
                    "دیگه تحمل ندارم",
                    "ازش متنفرم",
                    "خیلی حرصم گرفته",
                    "اعصابم داغونه",
                    "دلم میخواد بشکنم"
                ]
            },

            # ========= ترس =========

            {
                "emotion": "ترس",
                "weight": 28,
                "patterns": [
                    "میترسم شکست بخورم",
                    "خیلی استرس دارم",
                    "نگران آیندم",
                    "اضطراب دارم",
                    "احساس امنیت ندارم",
                    "دارم از ترس میمیرم",
                    "میترسم خراب بشه"
                ]
            },

            # ========= امید =========

            {
                "emotion": "امید",
                "weight": 26,
                "patterns": [
                    "هنوز امید دارم",
                    "فردا بهتر میشه",
                    "میتونم درستش کنم",
                    "تسلیم نمیشم",
                    "ادامه میدم",
                    "خدا بزرگه",
                    "همه چی درست میشه",
                    "توکل به خدا"
                ]
            },

            # ========= سردرگمی =========

            {
                "emotion": "سردرگمی",
                "weight": 28,
                "patterns": [
                    "نمیدونم چیکار کنم",
                    "بین دو راهی موندم",
                    "گیج شدم",
                    "نمیدونم تصمیم درست چیه",
                    "مغزم قفل کرده",
                    "حس میکنم گم شدم"
                ]
            },

            # ========= عشق =========

            {
                "emotion": "عشق",
                "weight": 30,
                "patterns": [
                    "دوستش دارم",
                    "عاشقشم",
                    "کنارش آرامش دارم",
                    "دنیا باهاش قشنگه",
                    "بهش وابسته شدم",
                    "فقط اونو میخوام"
                ]
            },

            # ========= خستگی =========

            {
                "emotion": "خستگی",
                "weight": 28,
                "patterns": [
                    "دیگه توان ندارم",
                    "خیلی خسته ام",
                    "حوصله هیچ کاری ندارم",
                    "کم آوردم",
                    "فقط میخوام بخوابم",
                    "از همه چی خسته شدم"
                ]
            },

            # ========= بی تفاوتی =========

            {
                "emotion": "بی تفاوتی",
                "weight": 24,
                "patterns": [
                    "دیگه برام مهم نیست",
                    "هرچی میخواد بشه",
                    "هیچی فرقی نداره",
                    "بی حس شدم",
                    "دیگه واکنشی ندارم"
                ]
            }
        ]

        # =========================================
        # emotion dictionary
        # =========================================

        self.emotion_dict = {

            'غم': {
                'keywords': {
                    'ناراحت': 10,
                    'غمگین': 10,
                    'دلگیر': 8,
                    'گریه': 8,
                    'اشک': 8,
                    'تنهایی': 10,
                    'دلتنگ': 9,
                    'شکست': 8,
                    'دلم گرفته': 12,
                }
            },

            'شادی': {
                'keywords': {
                    'خوشحال': 12,
                    'شاد': 10,
                    'موفق': 10,
                    'قبول شدم': 15,
                    'برنده': 10,
                    'عالی': 10,
                    'لبخند': 8,
                }
            },

            'ترس': {
                'keywords': {
                    'استرس': 10,
                    'ترس': 10,
                    'اضطراب': 10,
                    'نگران': 9,
                    'وحشت': 10,
                }
            },

            'خشم': {
                'keywords': {
                    'عصبانی': 12,
                    'خشم': 12,
                    'عصبی': 10,
                    'بی عدالتی': 10,
                    'حقمو خوردن': 12,
                }
            },

            'پشیمانی': {
                'keywords': {
                    'پشیمان': 14,
                    'کاش': 12,
                    'افسوس': 10,
                    'اشتباه کردم': 12,
                }
            },

            'امید': {
                'keywords': {
                    'امید': 14,
                    'توکل': 10,
                    'فردا بهتر میشه': 14,
                    'ادامه میدم': 12,
                }
            },

            'سردرگمی': {
                'keywords': {
                    'نمیدونم': 14,
                    'گیج': 12,
                    'موندم': 10,
                    'سردرگم': 14,
                }
            },

            'عشق': {
                'keywords': {
                    'عشق': 15,
                    'دوست دارم': 14,
                    'عاشق': 15,
                    'دلبستگی': 12,
                }
            },

            'خستگی': {
                'keywords': {
                    'خسته': 14,
                    'بی حوصله': 12,
                    'کم آوردم': 14,
                    'انرژی ندارم': 12,
                }
            },

            'افسردگی': {
                'keywords': {
                    'افسردگی': 16,
                    'بی امید': 14,
                    'هیچ انگیزه ای ندارم': 16,
                    'دلم میخواد نباشم': 18,
                    'میخوام بمیرم': 30,
                }
            },

            'بی تفاوتی': {
                'keywords': {
                    'فرقی نداره': 12,
                    'مهم نیست': 12,
                    'بی حس': 12,
                }
            }
        }

        # =========================================
        # ظاهر هر احساس
        # =========================================

        self.emotion_config = {
        
        'غم': {
            'color': '#e8f4ff',
            'icon': '😔',
            'verses': QURAN_VERSES.get('غم', [])
        },

        'شادی': {
            'color': '#e8f5e9',
            'icon': '😊',
            'verses': QURAN_VERSES.get('شادی', [])
        },

        'ترس': {
            'color': '#ffebee',
            'icon': '😨',
            'verses': QURAN_VERSES.get('ترس', [])
        },

        'خشم': {
            'color': '#fff3e0',
            'icon': '😠',
            'verses': QURAN_VERSES.get('خشم', [])
        },

        'پشیمانی': {
            'color': '#ede7f6',
            'icon': '😞',
            'verses': QURAN_VERSES.get('پشیمانی', [])
        },

        'امید': {
            'color': '#fff8e1',
            'icon': '🌟',
            'verses': QURAN_VERSES.get('امید', [])
        },

        'سردرگمی': {
            'color': '#e3f2fd',
            'icon': '😕',
            'verses': QURAN_VERSES.get('سردرگمی', [])
        },

        'عشق': {
            'color': '#fce4ec',
            'icon': '❤️',
            'verses': QURAN_VERSES.get('عشق', [])
        },

        'خستگی': {
            'color': '#f5f5f5',
            'icon': '😫',
            'verses': QURAN_VERSES.get('خستگی', [])
        },

        'افسردگی': {
            'color': '#e0e0e0',
            'icon': '😔',
            'verses': QURAN_VERSES.get('افسردگی', [])
        },

        'بی تفاوتی': {
            'color': '#eceff1',
            'icon': '😐',
            'verses': QURAN_VERSES.get('بی تفاوتی', [])
        },

        'default': {
            'color': '#f0f8ff',
            'icon': '🤲',
            'verses': QURAN_VERSES.get('default', [])
        
        }

    }

    def _is_persian(self, text):
    

        persian_pattern = re.compile(r'[\u0600-\u06FF]')

        return bool(persian_pattern.search(text))


    # =========================================
    # semantic match
    # =========================================

    def _semantic_match(self, text):

        best_emotion = None
        best_score = 0

        emotion_scores = {}

        for item in self.semantic_patterns:

            emotion = item['emotion']

            for pattern in item['patterns']:

                similarity = max(

                    fuzz.partial_ratio(
                        text,
                        pattern
                    ),

                    fuzz.token_set_ratio(
                        text,
                        pattern
                    )

                )

                # اگر شباهت خوب بود
                if similarity >= 70:

                    score = int(
                        item['weight'] *
                        (similarity / 100)
                    )

                    emotion_scores[emotion] = (
                        emotion_scores.get(emotion, 0)
                        + score
                    )

                    # ذخیره بهترین احساس
                    if emotion_scores[emotion] > best_score:

                        best_score = emotion_scores[emotion]

                        best_emotion = emotion

        return (
            best_emotion,
            best_score,
            emotion_scores
        )
    
    # =========================================
    # phrase match
    # =========================================

    def _phrase_match(self, text):
            
        scores = {}
        
        for emotion, phrases in EMOTION_PHRASES.items():
            emotion_score = 0
            for phrase in phrases:
                similarity = max(
                    fuzz.partial_ratio(text, phrase),
                    fuzz.token_set_ratio(text, phrase)
                )
                if similarity >= 70:
                    emotion_score += similarity
            
            scores[emotion] = emotion_score
        
        if sum(scores.values()) > 0:
            best_emotion = max(scores, key=scores.get)
            best_score = scores[best_emotion]
            
            # نرمالایز کردن به 100
            total = sum(scores.values())
            normalized_scores = {}
            if total > 0:
                for emotion, value in scores.items():
                    percent = int((value / total) * 100)
                    normalized_scores[emotion] = min(100, percent)  # محدود به 100
            
            return best_emotion, best_score, normalized_scores
        
        return None, 0, {}
    # =========================================
    # شدت احساس
    # =========================================

    def _apply_intensity(self, text, score):

        multiplier = 1.0

        for word, value in self.intensity_words.items():

            if word in text:
                multiplier *= value

        return int(score * multiplier)

    # =========================================
    # context rules
    # =========================================

    def _apply_context_rules(self, text, scores):
    
        if 'خسته' in text and 'زندگی' in text:
            scores['افسردگی'] = scores.get('افسردگی', 0) + 20

        if 'آینده' in text and 'میترسم' in text:
            scores['ترس'] = scores.get('ترس', 0) + 15

        if 'خدا' in text and 'امید' in text:
            scores['امید'] = scores.get('امید', 0) + 15

        if 'تنها' in text and 'هیچکس' in text:
            scores['غم'] = scores.get('غم', 0) + 15

        if 'عصبانی' in text and 'حق' in text:
            scores['خشم'] = scores.get('خشم', 0) + 15

        return scores

    # =========================================
    # negation check
    # =========================================

    def _check_negation(self, text, keyword):

        keyword_index = text.find(keyword)

        if keyword_index == -1:
            return False

        before_text = text[max(0, keyword_index - 20):keyword_index]

        for neg in self.negation_words:

            if neg in before_text:
                return True

        return False


    # =====================================
    # score to percent
    # =====================================

  

    # =========================================
    # build response
    # =========================================

    def _build_response(self, emotion, confidence, source='RuleEngine', scores=None):
            
        # اطمینان از اینکه confidence بین 0 تا 100 است
        if confidence > 100:
            confidence = 100
        elif confidence < 0:
            confidence = 0
        
        confidence = int(confidence)  # تبدیل به عدد صحیح
        
        config = self.emotion_config.get(emotion, self.emotion_config['default'])
        
        # گرفتن لیست آیات
        verses = config.get('verses', [])
        
        if verses:
            verse_data = random.choice(verses)
        else:
            verse_data = {
                "arabic": "",
                "translation": "",
                "surah": "",
                "ayah": "",
                "translator": ""
            }
        
        # نرمالایز کردن scores اگر وجود داشته باشد
        normalized_scores = {}
        if scores:
            total = sum(scores.values())
            if total > 0:
                for k, v in scores.items():
                    percent = int((v / total) * 100)
                    normalized_scores[k] = min(100, percent)  # محدود به 100
            else:
                normalized_scores = scores
        
        return {
            "emotion": emotion,
            "confidence": confidence,
            "icon": config.get('icon', '🤲'),
            "color": config.get('color', '#ffffff'),
            "scores": normalized_scores,  # استفاده از scores نرمالایز شده
            "verse_arabic": verse_data.get("arabic", ""),
            "verse_translation": verse_data.get("translation", ""),
            "surah": verse_data.get("surah", ""),
            "ayah": verse_data.get("ayah", ""),
            "translator": verse_data.get("translator", ""),
            "verse": verse_data.get("arabic", "")
        }
    # =========================================
    # default response
    # =========================================

    def _get_default_response(self):
            
        config = self.emotion_config['default']

        verses = config.get('verses', [])

        if verses:

            verse_data = random.choice(verses)

        else:

            verse_data = {
                "arabic": "لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا",
                "translation": "خداوند هیچکس را بیش از توانش تکلیف نمی‌کند",
                "surah": "بقره",
                "ayah": "286",
                "translator": "الهی قمشه‌ای"
            }

        return {

            'emotion': 'نامشخص',

            'confidence': 0,

            'method': 'fallback',

            'scores': {},

            'color': config.get('color', '#ECECEC'),

            'icon': config.get('icon', '🤲'),

            'verse': verse_data.get(
                "arabic",
                ""
            ),

            'verse_arabic': verse_data.get(
                "arabic",
                ""
            ),

            'verse_translation': verse_data.get(
                "translation",
                ""
            ),

            'surah': verse_data.get(
                "surah",
                ""
            ),

            'ayah': verse_data.get(
                "ayah",
                ""
            ),

            'translator': verse_data.get(
                "translator",
                ""
            )
        }
       

    # =========================================
    # load Present
    # =========================================

    def load_persent(self):

        if self.persent_loaded:
            return

        print("🔄 Loading PerSent...")

        try:

            self.persent = SentimentAnalyzer()

            self.persent.loadModel()

            self.persent_loaded = True

            print("✅ PerSent Loaded")

        except Exception as e:

            self.persent = None

            print(f"⚠️ PerSent Error: {e}")

    # =========================================
    # main analyze
    # =========================================

    def analyze(self, text):

        if not text or text.strip() == "":
            return self._get_default_response()

        processed = self.processor.preprocess(text)

        clean_text = processed['cleaned'].lower()


    # اگر متن فارسی نبود

        if not self._is_persian(clean_text):

            return {
                "emotion": "نامشخص",
                "confidence": 0,
                "scores": {},

                "verse": "لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا",

                "verse_arabic": "لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا",

                "verse_translation": "خداوند هیچکس را بیش از توانش تکلیف نمی‌کند",

                "surah": "بقره",

                "ayah": "286",

                "translator": "الهی قمشه‌ای",

                "method": "NonPersian",

                "color": "#ECECEC",

                "icon": "🤲"
            }



        # =====================================
        # Emergency
        # =====================================

        emergency_patterns = [

            (r'میخوام بمیرم', 'افسردگی', 100),
            (r'کاش بمیرم', 'افسردگی', 100),
            (r'نمیخوام زندگی کنم', 'افسردگی', 100),
            (r'همه چی تموم شد', 'غم', 90),
            (r'دیگه طاقت ندارم', 'خستگی', 90),

        ]

        for pattern, emotion, score in emergency_patterns:

            if re.search(pattern, clean_text):

                return self._build_response(
                    emotion,
                    score,
                    'Emergency'
                )

        # =====================================
        # Semantic
        # =====================================

        semantic_emotion, semantic_score, semantic_scores = self._semantic_match(clean_text)

        if semantic_emotion:

            semantic_score = self._apply_intensity(
                clean_text,
                semantic_score
            )

            return self._build_response(
                semantic_emotion,
                semantic_score,
                'Semantic',
                semantic_scores
            )

        # =====================================
        # Phrase Match
        # =====================================

        phrase_emotion, phrase_score,phrase_scores = self._phrase_match(clean_text)

        if phrase_emotion:

            return self._build_response(
                phrase_emotion,
                int(phrase_score),
                'PhraseMatch',
                phrase_scores
            )


        # در متد analyze، این قسمت رو اصلاح کنید:

        # =====================================
        # Dictionary scoring
        # =====================================

        scores = {
            emotion: 0
            for emotion in self.emotion_dict
        }

        for emotion, data in self.emotion_dict.items():
            for keyword, weight in data['keywords'].items():
                if keyword in clean_text:
                    has_negation = self._check_negation(clean_text, keyword)
                    if not has_negation:
                        scores[emotion] += weight

        # =====================================
        # Context Rules
        # =====================================

        scores = self._apply_context_rules(clean_text, scores)

        # خستگی واقعی
        if ('خسته' in text or 'خوابم میاد' in text or 'میخوام بخوابم' in text) and ('خوشحال' not in text and 'عالی' not in text):
            scores['خستگی'] += 30

        # بی حوصلگی اجتماعی
        if ('مهمونی' in text or 'جمع' in text) and ('حوصله نداشتم' in text or 'نرفتم' in text):
            scores['خستگی'] += 25

        # تنهایی
        if 'تنها' in text and 'هیچکس' in text:
            scores['غم'] += 25

        # ناامیدی
        if 'نمیشه' in text or 'دیگه نمیتونم' in text or 'بریدم' in text:
            scores['افسردگی'] += 30

        max_emotion = max(scores, key=scores.get)
        max_score = scores[max_emotion]
        total_score = sum(scores.values())

        # =========================================
        # اصلاح این بخش - محدود کردن به 100
        # =========================================

        if max_score >= 15:
            # محاسبه confidence با محدودیت
            confidence = max_score * 4
            
            # محدود کردن به 100
            if confidence > 100:
                confidence = 100
            
            confidence = self._apply_intensity(clean_text, confidence)
            
            # دوباره محدود کردن بعد از اعمال شدت
            if confidence > 100:
                confidence = 100
            
            # نرمالایز کردن scores به 100
            normalized_scores = {}
            if total_score > 0:
                for emotion, score in scores.items():
                    # تبدیل به درصد و محدود کردن
                    percent = int((score / total_score) * 100)
                    normalized_scores[emotion] = min(100, percent)
            else:
                normalized_scores = scores
            
            return self._build_response(
                max_emotion,
                int(confidence),  # تبدیل به int
                'RuleEngine',
                normalized_scores  # استفاده از scores نرمالایز شده
            )
        # =====================================
        # PerSent Fallback
        # =====================================

        if not self.persent_loaded:

            self.load_persent()

        if self.persent:

            try:

                result = self.persent.analyzeText(clean_text)

                if result:

                    emotion = max(
                        result,
                        key=result.get
                    )
                    best_score = result[emotion]
                    # اگر اطمینان کم بود => نامشخص
                    if best_score < 35:

                        return {
                            "emotion": "نامشخص",
                            "confidence": 0,
                            "scores": {},
                            "verse": "لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا",
                            "method": "Unknown",
                            "color": "#ECECEC",
                            'icon': '🤲'
                            
                        }


                    if emotion in self.emotion_config:

                        return self._build_response(
                            emotion,
                            int(result[emotion]),
                            'PerSent'
                        )

            except Exception as e:

                print(f"PerSent Error: {e}")

        return self._get_default_response()