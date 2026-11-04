# -*- coding: utf-8 -*-
"""
Comprehensive Unit Test Suite for Kurdish Language Intelligence System
Tests all components:
  - Master Persona, Narrative Sections, & Evocative Literary Expressions
  - Lexicon Categories A through N (Arabic, Persian, Turkish, Investigative,
    Historical, Psychological, Journalistic, Transitions, Scientific,
    English Investigative, Latin Legal, French, Russian, German)
  - Forensic & Scientific Terminology Adaptation
  - Script Enforcement & Zero-Latin Detector
  - Numbers Conversion & Safety Protection
  - Grammar Validation & Foreign Syntax Detection
  - TTS Audio Cadence Preparation
  - 7-Stage Quality Control Pipeline
"""
import unittest
import json
import re

import agent


class TestKurdishLexicon(unittest.TestCase):
    """Tests lexical purification across all categories A through N."""

    def test_lexicon_categories_loaded(self):
        self.assertGreaterEqual(len(agent.KURDISH_COMPREHENSIVE_LEXICON), 350)
        expected_cats = [
            "A_arabic", "B_persian", "C_turkish", "D_investigative",
            "E_historical", "F_psychological", "G_journalistic",
            "H_transitions", "I_scientific", "J_english_investigative",
            "K_latin_legal", "L_french", "M_russian", "N_german"
        ]
        for c in expected_cats:
            self.assertIn(c, agent.KURDISH_LEXICON_CATEGORIES)

    def test_category_a_arabic_loanwords(self):
        sample = "شاهید تەحقیقات لەسەر جەسەد ئەنجام دا و ئیعتراف وەرگیرا، موعەمما کەشف کرا و قەزیە داخرا."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("شاهید", purified)
        self.assertNotIn("تەحقیقات", purified)
        self.assertNotIn("جەسەد", purified)
        self.assertNotIn("ئیعتراف", purified)
        self.assertNotIn("موعەمما", purified)
        self.assertNotIn("کەشف", purified)
        self.assertNotIn("قەزیە", purified)

        self.assertIn("شایەتحاڵ", purified)
        self.assertIn("لێکۆڵینەوەکان", purified)
        self.assertIn("تەرم", purified)
        self.assertIn("دانپێدانان", purified)
        self.assertIn("مەتەڵ", purified)
        self.assertIn("دۆزینەوە", purified)
        self.assertIn("دۆسیە", purified)

    def test_category_b_persian_loanwords(self):
        sample = "سەرنەوشتی بازپرس لە پروندە و جاسوس نادیارە."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("سەرنەوشت", purified)
        self.assertNotIn("بازپرس", purified)
        self.assertNotIn("پروندە", purified)
        self.assertNotIn("جاسوس", purified)

        self.assertIn("چارەنووس", purified)
        self.assertIn("لێکۆڵەر", purified)
        self.assertIn("دۆسیە", purified)
        self.assertIn("سیخوڕ", purified)

    def test_category_c_turkish_loanwords(self):
        sample = "قاچاخچی لە بەلەدیە یەدەگ وەرگرت."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("قاچاخچی", purified)
        self.assertNotIn("بەلەدیە", purified)
        self.assertNotIn("یەدەگ", purified)

        self.assertIn("بازرگانی نایاسایی", purified)
        self.assertIn("شارەوانی", purified)
        self.assertIn("جێگرەوە", purified)

    def test_category_d_investigative_lexicon(self):
        sample = "موتەهەمین لە شوێنی تاوان جێپەنجە و بەڵگەی سەلمێنەریان بەجێهێشت."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("موتەهەمین", purified)
        self.assertIn("تۆمەتباران", purified)
        self.assertIn("بەڵگەی حاشاهەڵنەگر", purified)

    def test_category_e_historical_lexicon(self):
        sample = "مێژوونووسان لە سەردەمی کۆندا ڕووداوێکی مێژوویی تۆمار کرد."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertIn("تۆمارکەرانی مێژوو", purified)
        self.assertIn("لە چەرخی دێریندا", purified)

    def test_category_f_psychological_lexicon(self):
        sample = "بێدەنگییەکی سەیر و ترسی زۆر باڵی کێشابوو."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertIn("بێدەنگییەکی گوماناوی و سامناک", purified)
        self.assertIn("تۆقین و دڵەڕاوکێی قووڵ", purified)

    def test_category_g_journalistic_lexicon(self):
        sample = "ڕاگەیەنرا کە لە ڕاستیدا دەنگۆی ئەوە هەیە."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertIn("بەپێی لێکۆڵینەوەکان دەرکەوت کە", purified)
        self.assertIn("لە ڕاستیی دۆسیەکەدا", purified)

    def test_category_h_documentary_transitions(self):
        sample = "لە کتوپڕدا بەڵام ڕاستییەکە ئاشکرا بوو."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertIn("بە شێوەیەکی کتوپڕ و چاوەڕواننەکراو", purified)
        self.assertIn("بەڵام لە پشت پەردەی ڕووداوەکانەوە", purified)

    def test_category_i_scientific_accuracy(self):
        sample = "پشکنینی خوێن و تەنی نامۆ لە تاقیگەی تاوان شیکاری کران."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertIn("شیکاریی تاقیگەیی خوێن", purified)
        self.assertIn("تەنی بیانی و نادیار", purified)
        self.assertIn("تاقیگەی بەڵگەکانی تاوان", purified)

    def test_category_j_english_investigative_jargon(self):
        sample = (
            "پۆلیس بەدوای سیریاڵ کیڵەر دا دەگەڕا و سیناریۆ ی ئۆپەراسیۆن و تیمی لێکۆڵینەوە دانرا. "
            "دۆکیۆمێنت و کەیس لە ئارشیڤ دا پارێزرا، لە کاتێکدا ڤیکتم و سەسپێکت مۆتیڤ یان ئاشکرا بوو."
        )
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("سیریاڵ کیڵەر", purified)
        self.assertNotIn("سیناریۆ", purified)
        self.assertNotIn("ئۆپەراسیۆن", purified)
        self.assertNotIn("تیم", purified)
        self.assertNotIn("دۆکیۆمێنت", purified)
        self.assertNotIn("کەیس", purified)
        self.assertNotIn("ئارشیڤ", purified)
        self.assertNotIn("ڤیکتم", purified)
        self.assertNotIn("سەسپێکت", purified)
        self.assertNotIn("مۆتیڤ", purified)

        self.assertIn("بکوژی زنجیرەیی", purified)
        self.assertIn("ڕێڕەوی ڕووداو", purified)
        self.assertIn("کردە", purified)
        self.assertIn("دەستە", purified)
        self.assertIn("بەڵگەنامە", purified)
        self.assertIn("دۆسیە", purified)
        self.assertIn("قوربانی", purified)
        self.assertIn("گومانلێکراو", purified)
        self.assertIn("پاڵنەر", purified)

    def test_category_k_latin_legal_terms(self):
        sample = "بەپێی مۆدۆس ئۆپێراندی و ئالیبای گومانلێکراو، پۆست مۆرتەم ئەنجام درا."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("مۆدۆس ئۆپێراندی", purified)
        self.assertNotIn("ئالیبای", purified)
        self.assertNotIn("پۆست مۆرتەم", purified)

        self.assertIn("شێوازی تاوانکاری", purified)
        self.assertIn("بەڵگەی بێتاوانی", purified)
        self.assertIn("توێکاریی تەرم", purified)

    def test_category_l_french_terms(self):
        sample = "لە دۆسیێ ی نهێنی دا کلێشە و سابۆتاژ دژی ڕژێم دۆزرایەوە."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("دۆسیێ", purified)
        self.assertNotIn("کلێشە", purified)
        self.assertNotIn("سابۆتاژ", purified)
        self.assertNotIn("ڕژێم", purified)

        self.assertIn("پەڕگە", purified)
        self.assertIn("قسەی باو", purified)
        self.assertIn("تێکدانی ئەنقەست", purified)
        self.assertIn("دەسەڵاتدارێتی", purified)

    def test_category_m_russian_terms(self):
        sample = "ئەندامانی کەی جی بی و گولاگ لە سەردەمی تزار دا چالاک بوون."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("کەی جی بی", purified)
        self.assertNotIn("گولاگ", purified)
        self.assertNotIn("تزار", purified)

        self.assertIn("دەزگای هەواڵگریی سۆڤیەت", purified)
        self.assertIn("ئۆردوگای زۆرەملێی سۆڤیەت", purified)
        self.assertIn("قەیسەر", purified)

    def test_category_n_german_terms(self):
        sample = "ئەفسەرانی گێستاپۆ لە جەنگی بلیتزکریگ دا بەدوای دۆپڵگانگەر دا دەگەڕان."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertNotIn("گێستاپۆ", purified)
        self.assertNotIn("بلیتزکریگ", purified)
        self.assertNotIn("دۆپڵگانگەر", purified)

        self.assertIn("پۆلیسی نهێنیی نازی", purified)
        self.assertIn("جەنگی بروسکەیی", purified)
        self.assertIn("هاوشێوەی نهێنی", purified)


class TestForensicScientificAdaptation(unittest.TestCase):
    """Tests specialized scientific, archaeological, and military concept adaptations."""

    def test_genetic_and_forensic(self):
        sample = "لە ڕێگەی DNA analysis و Fingerprint analysis لەگەڵ Ballistics و Toxicology ئەنجامەکان دەرکەوتن."
        adapted = agent.adapt_forensic_scientific_terms(sample)
        self.assertIn("پشکنینی بۆماوەیی (دی ئێن ئەی)", adapted)
        self.assertIn("پشکنینی پەنجەمۆر", adapted)
        self.assertIn("شیکاریی زانستیی گوللە و چەک", adapted)
        self.assertIn("ژەهرناسیی پزیشکی دادوەری", adapted)

    def test_archaeology_and_dating(self):
        sample = "بەپێی Carbon dating لە ساڵی 500 BCE و تاقیکردنەوەی Stratigraphy سەلمێندرا."
        adapted = agent.adapt_forensic_scientific_terms(sample)
        self.assertIn("دیاریکردنی تەمەن بە کاربۆنی تیشکدەر", adapted)
        self.assertIn("پێش زایین", adapted)
        self.assertIn("چینناسیی شوێنەوار", adapted)

    def test_military_and_intelligence(self):
        sample = "دەستەی mercenaries لەگەڵ foreign soldiers لە intelligence agency خزمەتیان دەکرد."
        adapted = agent.adapt_forensic_scientific_terms(sample)
        self.assertIn("بەکرێگیراوانی بیانی", adapted)
        self.assertIn("سەربازانی بیانی", adapted)
        self.assertIn("دەزگای هەواڵگری", adapted)


class TestLatinScriptDetectorAndPurifier(unittest.TestCase):
    """Tests zero-Latin enforcement, transliteration, and protection of HTML/URLs."""

    def test_zero_latin_letters_remain_in_purified_text(self):
        sample = (
            'لێکۆڵەر بەدوای serial killer دا دەگەڕا و بەڵگەی DNA لە crime scene دۆزرایەوە. '
            'پشکنینی autopsy لەسەر victim ئەنجام درا لەلایەن police بە چەکی knife.'
        )
        purified = agent.purify_and_standardize_kurdish(sample)
        latin_words = re.findall(r"\b[A-Za-z]+\b", purified)
        self.assertEqual(len(latin_words), 0, f"Found unexpected Latin words: {latin_words}")
        self.assertIn("بکوژی زنجیرەیی", purified)
        self.assertIn("دی ئێن ئەی", purified)
        self.assertIn("شوێنی تاوان", purified)
        self.assertIn("توێکاریی پزیشکی", purified)
        self.assertIn("قوربانی", purified)
        self.assertIn("پۆلیس", purified)
        self.assertIn("چەقۆ", purified)

    def test_preserves_urls_html_tags_and_case_slugs(self):
        sample = (
            '<h4 id="case-1982" class="p-4 text-blood-400">دۆسیەی Chicago</h4>'
            '<p>سەردانی https://example.com/cases/123 بکە بۆ خوێندنەوەی بەڵگەی DNA.</p>'
        )
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertIn('<h4 id="case-1982" class="p-4 text-blood-400">', purified)
        self.assertIn("https://example.com/cases/123", purified)
        self.assertIn("دی ئێن ئەی", purified)
        self.assertIn("شیکاگۆ", purified)

    def test_acronym_transliteration(self):
        sample = "دەزگاکانی FBI و CIA و KGB و NASA بەدوای زانیاری کەوتن."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertIn("ئێف بی ئای", purified)
        self.assertIn("سی ئای ئەی", purified)
        self.assertIn("دەزگای هەواڵگریی سۆڤیەت", purified)
        self.assertIn("ناسا", purified)

    def test_proper_nouns_preservation(self):
        sample = "لە شارەکانی London و Paris و Moscow و Chicago گەشتی کرد لە سەردەمی Alexander the Great."
        purified = agent.purify_and_standardize_kurdish(sample)
        self.assertIn("لەندەن", purified)
        self.assertIn("پاریس", purified)
        self.assertIn("مۆسکۆ", purified)
        self.assertIn("شیکاگۆ", purified)
        self.assertIn("ئەسکەندەری مەزن", purified)


class TestSoraniNormalization(unittest.TestCase):
    """Tests Kurdish Unicode, punctuation, and character normalization."""

    def test_unicode_letter_unification(self):
        raw = "كۆمەڵێك لە دۆسیەكان كە لە ساڵی ١٩٩٠دا ڕوویانداوە."
        norm = agent.normalize_sorani_text(raw)
        self.assertNotIn("ك", norm)
        self.assertIn("ک", norm)

    def test_zwnj_stripping(self):
        raw = "دۆسیه‌ه\u200cکان و كه‌سه‌كان"
        norm = agent.normalize_sorani_text(raw)
        self.assertNotIn("\u200c", norm)
        self.assertIn("ە", norm)

    def test_arabic_yeh_and_teh_marbuta(self):
        raw = "قضیة و دەلیلى پزیشكى"
        norm = agent.normalize_sorani_text(raw)
        self.assertNotIn("ة", norm)
        self.assertNotIn("ى", norm)

    def test_kurdish_punctuation_normalization(self):
        raw = 'وتی, "ئەمە کێشەیە؟"؛ پاشان ڕۆیشت.'
        norm = agent.normalize_sorani_text(raw)
        self.assertIn("،", norm)
        self.assertIn("؛", norm)
        self.assertIn("«ئەمە کێشەیە؟»", norm)


class TestNumberConversion(unittest.TestCase):
    """Tests number-to-words conversion and protection of URLs/IDs/HTML."""

    def test_basic_integers(self):
        self.assertEqual(agent.kurdish_number_to_words(0), "سفر")
        self.assertEqual(agent.kurdish_number_to_words(5), "پێنج")
        self.assertEqual(agent.kurdish_number_to_words(14), "چواردە")
        self.assertEqual(agent.kurdish_number_to_words(100), "سەد")
        self.assertEqual(agent.kurdish_number_to_words(1982), "هەزار و نۆسەد و هەشتا و دوو")

    def test_ordinals(self):
        res1 = agent.convert_numbers_to_sorani_words("لە پلەی 1ەم و 24ەمین بوو")
        self.assertIn("یەکەم", res1)
        self.assertIn("بیست و چوارەمین", res1)

    def test_percentages(self):
        res = agent.convert_numbers_to_sorani_words("ڕێژەی 50% یان 75٪ بوو")
        self.assertIn("پەنجا لەسەد", res)
        self.assertIn("حەفتا و پێنج لەسەد", res)

    def test_numbers_with_suffixes(self):
        res = agent.convert_numbers_to_sorani_words("لە ساڵی 1982دا ڕوویدا")
        self.assertIn("هەزار و نۆسەد و هەشتا و دوودا", res)

    def test_preserves_urls_html_and_ids(self):
        sample = '<h4 id="case-1982" class="p-4">سەردانی https://archive.org/cases/1982 بکە</h4>'
        res = agent.convert_numbers_to_sorani_words(sample)
        self.assertIn('id="case-1982"', res)
        self.assertIn("https://archive.org/cases/1982", res)
        self.assertIn('<h4 id="case-1982" class="p-4">', res)


class TestGrammarAndForeignDetection(unittest.TestCase):
    """Tests Sorani grammar validation and foreign syntax detection."""

    def test_detects_persian_and_arabic_syntax(self):
        bad_text = "تاوانەکە توسط بکوژەکە ئەنجامدرا من قبل پۆلیس تەحقیق کرا."
        issues = agent.detect_foreign_phrases(bad_text)
        matches = [i["match"] for i in issues]
        self.assertIn("توسط", matches)
        self.assertIn("من قبل", matches)

    def test_grammar_validation_score(self):
        bad_text = "كەیسەكە توسط پۆلیس تەحقیق كرا."
        val = agent.validate_sorani_grammar(bad_text)
        self.assertFalse(val["is_valid"])
        self.assertLess(val["score"], 80.0)

    def test_grammar_validation_clean_text(self):
        clean_text = "دۆسیەی ونبوونی شەمەندەفەرەکە لە نێوان تەمومژدا، ڕووداوێکی تەمومژاوی بوو."
        val = agent.validate_sorani_grammar(clean_text)
        self.assertTrue(val["is_valid"])
        self.assertGreaterEqual(val["score"], 90.0)


class TestSentenceStructureImprovement(unittest.TestCase):
    """Tests rhythm and sentence structure improvements."""

    def test_duplicate_conjunctions(self):
        sample = "تاوانەکە ئاشکرا بوو وە و بەڵگەکان وەرگیران لە لە ناوچەکە."
        improved = agent.improve_sorani_sentence_structure(sample)
        self.assertNotIn("وە و", improved)
        self.assertNotIn("لە لە", improved)
        self.assertIn("و بەڵگەکان", improved)
        self.assertIn("لە ناوچەکە", improved)


class TestTTSPreparation(unittest.TestCase):
    """Tests preparation of text specifically for Gemini TTS narration."""

    def test_prepare_tts_cleans_html_and_converts_numbers(self):
        mock_case = {
            "title": "دۆسیەی نهێنی 1974",
            "description": "ڕووداوێکی تەمومژاوی کە 3 کەس تێیدا ونبوون.",
            "location": "سلێمانی، باشووری کوردستان",
            "details": "<h4 class=\"text-red\">سەرەتای دۆسیەکە</h4><p>تەحقیقات دەستی پێکرد لە ساڵی 1974دا.</p>",
            "facts": ["بەڵگەی یەکەم دۆزرایەوە"],
            "theories": ["تیۆری ونبوون"],
        }
        tts_text = agent.prepare_kurdish_tts_text(mock_case)
        self.assertNotIn("<h4", tts_text)
        self.assertNotIn("</p>", tts_text)
        self.assertNotIn("1974", tts_text)
        self.assertIn("هەزار و نۆسەد و حەفتا و چوار", tts_text)
        self.assertIn("لێکۆڵینەوەکان", tts_text)

    def test_tts_style_metadata(self):
        self.assertIn("Solemn, deeply suspenseful Kurdish documentary narrator", agent.GEMINI_TTS_STYLE)
        self.assertIn("natural breathing pauses", agent.GEMINI_TTS_STYLE)
        self.assertIn("Central Kurdish Sorani phonetics", agent.GEMINI_TTS_STYLE)


class TestQualityControlPipeline(unittest.TestCase):
    """Tests the 7-stage quality control engine."""

    def test_full_qc_pipeline_execution(self):
        mock_case = {
            "title": "دۆسیەی قەڵای دێرین",
            "description": "ڕووداوێکی تەمومژاوی لە نێوان تەمومژدا کە سەرەداوە ونبووەکانی لێکۆڵینەوە دەستی پێکرد.",
            "location": "هەولێر، باشووری کوردستان",
            "details": "<h4 class=\"title\">سەرەتای دۆسیەکە</h4><p>شایەتحاڵەکان بەڵگەی حاشاهەڵنەگریان پێشکەش کرد.</p>",
            "facts": ["بەڵگەی یەکەم دۆزرایەوە", "پشکنینی پزیشکی دادوەری ئەنجام درا"],
            "theories": ["تیۆری سەربەخۆ"],
            "poll": {
                "question": "ئایا ئەم نهێنییە ئاشکرا دەبێت؟",
                "options": ["بەڵێ", "نەخێر", "پێویستی بە کاتە"]
            }
        }
        qc = agent.run_kurdish_quality_control(mock_case)
        self.assertTrue(qc["passed"])
        self.assertEqual(len(qc["stages_completed"]), 7)
        self.assertIn("purified_case", qc)
        self.assertIn("tts_sample_preview", qc)


class TestDocumentaryPersonaAndIntegrity(unittest.TestCase):
    """Tests that Master Persona and Narrative Sections are correctly defined."""

    def test_persona_and_sections_defined(self):
        self.assertIn("investigative documentary writer", agent.MASTER_DOCUMENTARY_PERSONA)
        self.assertIn("CINEMATIC OPENING HOOK", agent.MASTER_DOCUMENTARY_PERSONA)
        self.assertGreaterEqual(len(agent.DOCUMENTARY_NARRATIVE_SECTIONS), 6)
        self.assertGreaterEqual(len(agent.KURDISH_LITERARY_EXPRESSIONS), 8)

    def test_red_line_peshmerga_preservation(self):
        # In non-Kurdish location, foreign soldiers must not be called Peshmerga
        text = "پێشمەرگەی ئەمریکی لە شەڕەکەدا بەشدار بوو."
        purified = agent.purify_and_standardize_kurdish(text, is_kurdish_region=False)
        self.assertNotIn("پێشمەرگە", purified)
        self.assertIn("سەرباز", purified)

        # In Kurdish location, Peshmerga should NOT be replaced
        text_kurd = "هێزی پێشمەرگە لە باشووری کوردستان پارێزگارییان دەکرد."
        purified_kurd = agent.purify_and_standardize_kurdish(text_kurd, is_kurdish_region=True)
        self.assertIn("پێشمەرگە", purified_kurd)


if __name__ == "__main__":
    unittest.main()
