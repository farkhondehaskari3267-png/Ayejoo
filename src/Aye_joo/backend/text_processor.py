
import re

from hazm import Normalizer
from hazm import Lemmatizer
from hazm import word_tokenize
from hazm import stopwords_list


class TextProcessor:

    def __init__(self):

        # =========================
        # Hazm Tools
        # =========================

        self.normalizer = Normalizer()
        self.lemmatizer = Lemmatizer()

        # =========================
        # Stopwords Cache
        # =========================

        self.stopwords = set(stopwords_list())

        # =========================
        # Emoji Regex Cache
        # =========================

        self.emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"
            u"\U0001F300-\U0001F5FF"
            u"\U0001F680-\U0001F6FF"
            u"\U0001F1E0-\U0001F1FF"
            "]+",
            flags=re.UNICODE
        )

    # =====================================
    # Normalize Text
    # =====================================

    def normalize(self, text):

        if not text:
            return ""

        # نرمال‌سازی استاندارد
        text = self.normalizer.normalize(text)

        # حذف کشیدگی زیاد حروف
        # مثال:
        # عاااالی -> عاالی
        text = re.sub(r'(.)\1{2,}', r'\1\1', text)

        # حذف "ا" اضافی آخر جمله
        text = re.sub(r'\s+ا\s*$', '', text)

        # حذف "ا" جدا وسط متن
        text = re.sub(r'\s+ا\s', ' ', text)

        # اصلاح فاصله‌ها
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    # =====================================
    # Clean Raw Text
    # =====================================

    def clean_text(self, text):

        if not text:
            return ""

        # حذف ایموجی
        text = self.emoji_pattern.sub('', text)

        # حذف کاراکترهای خاص
        text = re.sub(r'[^\w\sآ-ی]', ' ', text)

        # حذف فاصله اضافی
        text = re.sub(r'\s+', ' ', text)

        return text.strip()

    # =====================================
    # Tokenize
    # =====================================

    def tokenize(self, text):

        if not text:
            return []

        return word_tokenize(text)

    # =====================================
    # Remove Stopwords
    # =====================================

    def remove_stopwords(self, tokens):

        if not tokens:
            return []

        return [
            token for token in tokens
            if token not in self.stopwords
        ]

    # =====================================
    # Lemmatize
    # =====================================

    def lemmatize(self, tokens):

        if not tokens:
            return []

        lemmas = []

        for token in tokens:

            try:
                lemma = self.lemmatizer.lemmatize(token)
                lemmas.append(lemma)

            except Exception:
                lemmas.append(token)

        return lemmas

    # =====================================
    # Full Pipeline
    # =====================================

    def preprocess(self, text):

        if not text:

            return {
                'original': '',
                'cleaned': '',
                'tokens': [],
                'tokens_no_stopwords': [],
                'lemmas': []
            }

        # =========================
        # Step 1: Clean
        # =========================

        cleaned_text = self.clean_text(text)

        # =========================
        # Step 2: Normalize
        # =========================

        normalized_text = self.normalize(cleaned_text)

        # =========================
        # Step 3: Tokenize
        # =========================

        tokens = self.tokenize(normalized_text)

        # =========================
        # Step 4: Remove Stopwords
        # =========================

        tokens_no_stopwords = self.remove_stopwords(tokens)

        # =========================
        # Step 5: Lemmatize
        # =========================

        lemmas = self.lemmatize(tokens_no_stopwords)

        return {
            'original': text,
            'cleaned': normalized_text,
            'tokens': tokens,
            'tokens_no_stopwords': tokens_no_stopwords,
            'lemmas': lemmas
        }
