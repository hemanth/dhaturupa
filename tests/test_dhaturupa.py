"""Tests for the dhaturupa package."""

from __future__ import annotations

import json
import pytest

from dhaturupa import conjugate, get_all_lakaras, get_dhatu_info, list_dhatus, search_dhatus
from dhaturupa.conjugation import apply_guna, apply_vrddhi, _get_strong_weak_stems
from dhaturupa.transliteration import iast_to_devanagari, devanagari_to_iast
from dhaturupa.formatter import format_table, format_all_lakaras
from dhaturupa.data.dhatu_data import DHATU_DATA, GANA_NAMES


# ═══════════════════════════════════════════════════════════════════════════
# Data integrity
# ═══════════════════════════════════════════════════════════════════════════

class TestDhatuData:
    """Verify the dhātu database is well-formed."""

    def test_dhatu_count(self):
        """Should have at least 80 dhātus."""
        assert len(DHATU_DATA) >= 80

    def test_all_ganas_represented(self):
        """Every gaṇa (1-10) should have at least one root."""
        ganas_present = {d['gana'] for d in DHATU_DATA.values()}
        for g in range(1, 11):
            assert g in ganas_present, f"Gaṇa {g} missing from data"

    def test_gana_names(self):
        """GANA_NAMES should map all 10 gaṇas."""
        assert len(GANA_NAMES) == 10
        for g in range(1, 11):
            assert g in GANA_NAMES

    def test_pada_values(self):
        """All pada values should be P, A, or U."""
        for root, data in DHATU_DATA.items():
            assert data['pada'] in ('P', 'A', 'U'), (
                f"Invalid pada '{data['pada']}' for dhātu '{root}'"
            )

    def test_required_fields(self):
        """Each dhātu entry must have gana, pada, meaning, root_vowel."""
        for root, data in DHATU_DATA.items():
            for field in ('gana', 'pada', 'meaning', 'root_vowel'):
                assert field in data, f"'{root}' missing field '{field}'"


# ═══════════════════════════════════════════════════════════════════════════
# Vowel gradation
# ═══════════════════════════════════════════════════════════════════════════

class TestVowelGradation:
    """Test guṇa and vṛddhi vowel changes."""

    @pytest.mark.parametrize("vowel,expected", [
        ('i', 'e'), ('ī', 'e'),
        ('u', 'o'), ('ū', 'o'),
        ('ṛ', 'ar'),
        ('a', 'a'), ('ā', 'a'),
    ])
    def test_guna(self, vowel, expected):
        assert apply_guna(vowel) == expected

    @pytest.mark.parametrize("vowel,expected", [
        ('a', 'ā'), ('ā', 'ā'),
        ('i', 'ai'), ('ī', 'ai'),
        ('u', 'au'), ('ū', 'au'),
        ('ṛ', 'ār'),
    ])
    def test_vrddhi(self, vowel, expected):
        assert apply_vrddhi(vowel) == expected


# ═══════════════════════════════════════════════════════════════════════════
# Stem formation
# ═══════════════════════════════════════════════════════════════════════════

class TestStemFormation:
    """Test present-tense stem generation for key dhātus."""

    @pytest.mark.parametrize("dhatu,expected_stem", [
        ('bhū', 'bhava'),       # Gaṇa 1 — ū → o → av before a
        ('gam', 'gaccha'),      # Gaṇa 1 — irregular
        ('pac', 'paca'),        # Gaṇa 1 — a unchanged
        ('ji', 'jaya'),         # Gaṇa 1 — i → e → ay
        ('nī', 'naya'),         # Gaṇa 1 — ī → e → ay
        ('ad', 'ad'),           # Gaṇa 2 — no vikaraṇa
        ('as', 'as'),           # Gaṇa 2
        ('hu', 'juho'),         # Gaṇa 3 — reduplication
        ('dā', 'dadā'),         # Gaṇa 3
        ('div', 'dīvya'),       # Gaṇa 4 — special stem
        ('kṛ', 'karo'),         # Gaṇa 8
        ('tan', 'tano'),        # Gaṇa 8
        ('krī', 'krīṇā'),      # Gaṇa 9
        ('jñā', 'jānā'),       # Gaṇa 9
    ])
    def test_stem(self, dhatu, expected_stem):
        data = DHATU_DATA[dhatu]
        strong, weak = _get_strong_weak_stems(dhatu, data['gana'], data.get('root_vowel', ''))
        assert strong == expected_stem, f"Strong stem of '{dhatu}' = '{strong}', expected '{expected_stem}'"


# ═══════════════════════════════════════════════════════════════════════════
# Conjugation
# ═══════════════════════════════════════════════════════════════════════════

class TestConjugate:
    """Test the main conjugation API."""

    def test_bhu_lat_parasmaipada(self):
        """√bhū in laṭ-lakāra should produce bhavati etc."""
        result = conjugate('bhū')
        assert result is not None
        assert result['dhatu'] == 'bhū'
        assert result['gana'] == 1
        assert result['lakara'] == 'laṭ'
        forms = result['forms']
        assert forms['prathama']['ekavacana'] == 'bhavati'
        assert forms['prathama']['dvivacana'] == 'bhavataḥ'
        assert forms['prathama']['bahuvacana'] == 'bhavanti'
        assert forms['madhyama']['ekavacana'] == 'bhavasi'
        assert forms['uttama']['ekavacana'] == 'bhavāmi'

    def test_pac_lat(self):
        """√pac produces pacati etc."""
        result = conjugate('pac')
        assert result is not None
        assert result['forms']['prathama']['ekavacana'] == 'pacati'

    def test_unknown_dhatu_returns_none(self):
        assert conjugate('xyz') is None

    def test_unknown_lakara_returns_none(self):
        assert conjugate('bhū', lakara='xyz') is None

    def test_result_structure(self):
        """Check all expected keys are present."""
        result = conjugate('bhū')
        assert result is not None
        for key in ('dhatu', 'gana', 'gana_name', 'meaning', 'lakara',
                     'lakara_name', 'pada', 'stem', 'forms'):
            assert key in result
        for purusha in ('prathama', 'madhyama', 'uttama'):
            assert purusha in result['forms']
            for vacana in ('ekavacana', 'dvivacana', 'bahuvacana'):
                assert vacana in result['forms'][purusha]

    def test_lot_lakara(self):
        """Imperative forms."""
        result = conjugate('bhū', lakara='loṭ')
        assert result is not None
        assert result['forms']['prathama']['ekavacana'] == 'bhavatu'
        assert result['forms']['uttama']['ekavacana'] == 'bhavāni'

    def test_vidhilin_lakara(self):
        """Optative forms."""
        result = conjugate('bhū', lakara='vidhiliṅ')
        assert result is not None
        assert result['forms']['prathama']['ekavacana'] == 'bhavet'
        assert result['forms']['uttama']['ekavacana'] == 'bhaveyam'

    def test_pada_override(self):
        """Specifying pada should override the dhātu's natural pada."""
        result = conjugate('bhū', pada='ātmanepada')
        assert result is not None
        assert result['pada'] == 'ātmanepada'
        assert result['forms']['prathama']['ekavacana'] == 'bhavate'

    def test_json_serializable(self):
        """The result should be JSON-serializable."""
        result = conjugate('bhū')
        serialized = json.dumps(result, ensure_ascii=False)
        assert isinstance(serialized, str)


class TestGetAllLakaras:
    """Test getting all lakāra conjugations at once."""

    def test_returns_all_lakaras(self):
        result = get_all_lakaras('bhū')
        assert result is not None
        assert 'laṭ' in result
        assert 'loṭ' in result
        assert 'vidhiliṅ' in result
        assert 'lṛṭ' in result

    def test_unknown_dhatu(self):
        assert get_all_lakaras('xyz') is None


# ═══════════════════════════════════════════════════════════════════════════
# Core lookup functions
# ═══════════════════════════════════════════════════════════════════════════

class TestCoreFunctions:
    """Test get_dhatu_info, list_dhatus, search_dhatus."""

    def test_get_dhatu_info(self):
        info = get_dhatu_info('bhū')
        assert info is not None
        assert info['dhatu'] == 'bhū'
        assert info['gana'] == 1
        assert info['gana_name'] == 'bhvādi'
        assert info['pada'] == 'parasmaipada'

    def test_get_dhatu_info_not_found(self):
        assert get_dhatu_info('xyz') is None

    def test_list_all(self):
        all_dhatus = list_dhatus()
        assert len(all_dhatus) >= 80

    def test_list_by_gana(self):
        gana1 = list_dhatus(gana=1)
        assert len(gana1) >= 5
        assert all(d['gana'] == 1 for d in gana1)

    def test_search_by_meaning(self):
        results = search_dhatus('to cook')
        assert any(r['dhatu'] == 'pac' for r in results)

    def test_search_by_root(self):
        results = search_dhatus('bhū')
        assert any(r['dhatu'] == 'bhū' for r in results)


# ═══════════════════════════════════════════════════════════════════════════
# Transliteration
# ═══════════════════════════════════════════════════════════════════════════

class TestTransliteration:
    """Test IAST ↔ Devanāgarī conversion."""

    @pytest.mark.parametrize("iast,devanagari", [
        ('bhavati', 'भवति'),
        ('gacchati', 'गच्छति'),
        ('karoti', 'करोति'),
        ('namaḥ', 'नमः'),
    ])
    def test_iast_to_devanagari(self, iast, devanagari):
        assert iast_to_devanagari(iast) == devanagari

    @pytest.mark.parametrize("devanagari,iast", [
        ('भवति', 'bhavati'),
        ('नमः', 'namaḥ'),
    ])
    def test_devanagari_to_iast(self, devanagari, iast):
        assert devanagari_to_iast(devanagari) == iast


# ═══════════════════════════════════════════════════════════════════════════
# Formatter
# ═══════════════════════════════════════════════════════════════════════════

class TestFormatter:
    """Test output formatting."""

    def test_format_table_returns_string(self):
        result = conjugate('bhū')
        table_str = format_table(result)
        assert isinstance(table_str, str)
        assert 'bhavati' in table_str
        assert 'bhū' in table_str

    def test_format_devanagari(self):
        result = conjugate('bhū')
        table_str = format_table(result, script='devanagari')
        assert isinstance(table_str, str)
        # Should contain some Devanāgarī characters
        assert 'भ' in table_str

    def test_format_all_lakaras(self):
        all_results = get_all_lakaras('bhū')
        formatted = format_all_lakaras(all_results)
        assert isinstance(formatted, str)
        assert 'laṭ' in formatted


# ═══════════════════════════════════════════════════════════════════════════
# JSON API
# ═══════════════════════════════════════════════════════════════════════════

from dhaturupa.json_api import (
    conjugate_json,
    get_all_lakaras_json,
    get_dhatu_info_json,
    list_dhatus_json,
    search_dhatus_json,
)


class TestJsonApi:
    """Test JSON API variants."""

    def test_conjugate_json(self):
        result = conjugate_json('bhū')
        assert result is not None
        parsed = json.loads(result)
        assert parsed['dhatu'] == 'bhū'
        assert parsed['forms']['prathama']['ekavacana'] == 'bhavati'

    def test_conjugate_json_pretty(self):
        result = conjugate_json('bhū', pretty=True)
        assert result is not None
        assert '\n' in result  # pretty-printed has newlines
        parsed = json.loads(result)
        assert parsed['dhatu'] == 'bhū'

    def test_conjugate_json_not_found(self):
        assert conjugate_json('xyz') == 'null'

    def test_get_all_lakaras_json(self):
        result = get_all_lakaras_json('bhū')
        assert result is not None
        parsed = json.loads(result)
        assert 'laṭ' in parsed
        assert 'loṭ' in parsed

    def test_get_all_lakaras_json_not_found(self):
        assert get_all_lakaras_json('xyz') == 'null'

    def test_get_dhatu_info_json(self):
        result = get_dhatu_info_json('gam')
        assert result is not None
        parsed = json.loads(result)
        assert parsed['dhatu'] == 'gam'
        assert parsed['meaning'] == 'to go'

    def test_get_dhatu_info_json_not_found(self):
        assert get_dhatu_info_json('xyz') == 'null'

    def test_list_dhatus_json(self):
        result = list_dhatus_json()
        parsed = json.loads(result)
        assert isinstance(parsed, list)
        assert len(parsed) >= 80

    def test_list_dhatus_json_by_gana(self):
        result = list_dhatus_json(gana=1)
        parsed = json.loads(result)
        assert all(d['gana'] == 1 for d in parsed)

    def test_search_dhatus_json(self):
        result = search_dhatus_json('to cook')
        parsed = json.loads(result)
        assert any(d['dhatu'] == 'pac' for d in parsed)

    def test_unicode_preserved(self):
        """JSON output should preserve IAST diacritics, not escape them."""
        result = conjugate_json('bhū')
        assert result is not None
        assert 'bhū' in result  # not escaped as \\u
        assert 'bhavati' in result


# ═══════════════════════════════════════════════════════════════════════════
# Reverse lookup
# ═══════════════════════════════════════════════════════════════════════════

from dhaturupa.reverse import get_root, get_root_summary
from dhaturupa.json_api import get_root_json


class TestReverseLookup:
    """Test form → root reverse lookup."""

    def test_bhavati(self):
        results = get_root('bhavati')
        assert len(results) >= 1
        assert results[0]['dhatu'] == 'bhū'
        assert results[0]['lakara'] == 'laṭ'
        assert results[0]['purusha'] == 'prathama'
        assert results[0]['vacana'] == 'ekavacana'

    def test_gacchati(self):
        results = get_root('gacchati')
        assert any(r['dhatu'] == 'gam' for r in results)

    def test_karoti(self):
        results = get_root('karoti')
        assert any(r['dhatu'] == 'kṛ' for r in results)

    def test_imperative_form(self):
        results = get_root('bhavatu')
        assert any(r['dhatu'] == 'bhū' and r['lakara'] == 'loṭ' for r in results)

    def test_not_found(self):
        results = get_root('xyznotaword')
        assert results == []

    def test_get_root_summary(self):
        summaries = get_root_summary('bhavati')
        assert len(summaries) >= 1
        assert '√bhū' in summaries[0]
        assert 'laṭ' in summaries[0]

    def test_get_root_json(self):
        result = get_root_json('bhavati')
        parsed = json.loads(result)
        assert isinstance(parsed, list)
        assert parsed[0]['dhatu'] == 'bhū'


# ═══════════════════════════════════════════════════════════════════════════
# Input validation
# ═══════════════════════════════════════════════════════════════════════════

class TestInputValidation:
    """Test that bad inputs don't crash."""

    def test_conjugate_none(self):
        assert conjugate(None) is None

    def test_conjugate_empty(self):
        assert conjugate('') is None

    def test_conjugate_number(self):
        assert conjugate(123) is None

    def test_search_empty(self):
        assert search_dhatus('') == []

    def test_search_none(self):
        assert search_dhatus(None) == []

    def test_list_invalid_gana(self):
        with pytest.raises(ValueError):
            list_dhatus(gana=99)


# ═══════════════════════════════════════════════════════════════════════════
# Strong/weak stem alternation
# ═══════════════════════════════════════════════════════════════════════════

class TestStrongWeakStems:
    """Test that strong/weak stems are used in correct positions."""

    def test_kr_strong_weak(self):
        """√kṛ: karoti (strong) vs kurvanti (weak)."""
        r = conjugate('kṛ')
        assert r['forms']['prathama']['ekavacana'] == 'karoti'
        assert 'kurv' in r['forms']['prathama']['bahuvacana']

    def test_sru_strong_weak(self):
        """√śru: śṛṇoti (strong) vs śṛṇvanti (weak)."""
        r = conjugate('śru')
        assert r['forms']['prathama']['ekavacana'] == 'śṛṇoti'
        assert 'śṛṇv' in r['forms']['prathama']['bahuvacana']

    def test_bhu_no_alternation(self):
        """√bhū (gaṇa 1): same stem throughout."""
        r = conjugate('bhū')
        assert r['forms']['prathama']['ekavacana'] == 'bhavati'
        assert r['forms']['prathama']['bahuvacana'] == 'bhavanti'


# ═══════════════════════════════════════════════════════════════════════════
# New dhātus
# ═══════════════════════════════════════════════════════════════════════════

class TestNewDhatus:
    """Test newly added dhātus."""

    def test_pa_drink(self):
        r = conjugate('pā')
        assert r is not None
        assert r['forms']['prathama']['ekavacana'] == 'pibati'

    def test_ya_go(self):
        r = conjugate('yā')
        assert r is not None
        assert r['forms']['prathama']['ekavacana'] == 'yāti'

    def test_bhi_fear(self):
        r = conjugate('bhī')
        assert r is not None
        assert 'bibhe' in r['forms']['prathama']['ekavacana']

    def test_yudh_fight(self):
        r = conjugate('yudh')
        assert r is not None
        assert 'yudhya' in r['forms']['prathama']['ekavacana']


# ═══════════════════════════════════════════════════════════════════════════
# Cache mutation safety
# ═══════════════════════════════════════════════════════════════════════════

class TestCacheSafety:
    """Test that mutating get_root results doesn't corrupt the cache."""

    def test_mutation_isolation(self):
        from dhaturupa import get_root
        r1 = get_root('bhavati')
        if r1:
            r1[0]['dhatu'] = 'MUTATED'
        r2 = get_root('bhavati')
        assert r2[0]['dhatu'] == 'bhū'


# ═══════════════════════════════════════════════════════════════════════════
# JSON API null returns
# ═══════════════════════════════════════════════════════════════════════════

class TestJsonApiNull:
    """Test JSON API returns 'null' for missing items."""

    def test_conjugate_json_null(self):
        from dhaturupa import conjugate_json
        assert conjugate_json('nonexistent') == 'null'

    def test_get_dhatu_info_json_null(self):
        from dhaturupa.json_api import get_dhatu_info_json
        assert get_dhatu_info_json('nonexistent') == 'null'





class TestReverseTrace:
    """Tests for semantic reverse dhātu tracing (dhaturupa.trace)."""

    def test_trace_exact_iast_and_devanagari(self):
        from dhaturupa import trace
        res_iast = trace("bhavati")
        res_deva = trace("भवति")
        assert len(res_iast) >= 1
        assert res_iast[0]["dhatu"] == "bhū"
        assert res_iast[0]["lakara"] == "laṭ"
        assert res_iast[0]["purusha"] == "prathama"
        assert res_iast[0]["vacana"] == "ekavacana"
        assert res_deva[0]["dhatu"] == "bhū"
        assert res_deva[0]["match_type"] == "exact"

    def test_trace_upasarga_peeling_and_idiomatic_shift(self):
        from dhaturupa import trace
        res = trace("अनुभवति", context="he experiences joy")
        assert len(res) >= 1
        assert res[0]["dhatu"] == "bhū"
        assert res[0]["upasarga"] == "anu"
        assert res[0]["upasarga_deva"] == "अनु"
        assert res[0]["idiomatic_shift"] is True
        assert "experience" in res[0]["effective_meaning"]
        assert res[0]["semantic_score"] > 0

    def test_trace_upasarga_agam_come(self):
        from dhaturupa import trace
        res = trace("आगच्छति", context="he arrives home")
        assert len(res) >= 1
        assert res[0]["dhatu"] == "gam"
        assert res[0]["upasarga"] == "ā"
        assert "come" in res[0]["effective_meaning"] or "arrive" in res[0]["effective_meaning"]

    def test_trace_semantic_context_disambiguates_tense(self):
        from dhaturupa import trace
        # Test context cues on tense/mood when form has multiple matches or cues
        res_past = trace("अभवत्", context="yesterday he became king")
        assert res_past[0]["dhatu"] == "bhū"
        assert res_past[0]["lakara"] == "laṅ"
        assert res_past[0]["semantic_score"] > 0

    def test_trace_morphological_fallback_for_unindexed_form(self):
        from dhaturupa import trace
        # Synthetic/variant form not in exact index should still trace via Pāṇinian fallback
        res = trace("gacchati")
        assert res[0]["dhatu"] == "gam"
        res_fb = trace("paṭhanti")
        assert len(res_fb) >= 1
        assert res_fb[0]["dhatu"] == "paṭh"

    def test_trace_json_output(self):
        import json
        from dhaturupa import trace_json
        payload = json.loads(trace_json("अनुभवति", context="experiences"))
        assert isinstance(payload, list)
        assert payload[0]["dhatu"] == "bhū"
        assert payload[0]["upasarga"] == "anu"

    def test_trace_lit_perfect_forms(self):
        from dhaturupa import trace
        for form, expected_root in [
            ("बभूव", "bhū"),
            ("चकार", "kṛ"),
            ("उवाच", "vac"),
            ("जगाम", "gam"),
            ("ददौ", "dā"),
        ]:
            res = trace(form)
            assert len(res) >= 1, f"no trace for {form}"
            assert res[0]["dhatu"] == expected_root
            assert res[0]["lakara"] == "liṭ"
            assert res[0]["purusha"] == "prathama"
            assert res[0]["vacana"] == "ekavacana"

    def test_trace_gana7_internal_consonant_sandhi(self):
        from dhaturupa import trace
        for form, expected_root in [
            ("रुणद्धि", "rudh"),
            ("भिनत्ति", "bhid"),
            ("छिनत्ति", "chid"),
            ("युनक्ति", "yuj"),
            ("भुनक्ति", "bhuj"),
            ("एति", "i"),
        ]:
            res = trace(form)
            assert len(res) >= 1, f"no trace for {form}"
            assert res[0]["dhatu"] == expected_root
            assert res[0]["lakara"] == "laṭ"
            assert res[0]["purusha"] == "prathama"
            assert res[0]["vacana"] == "ekavacana"

    def test_trace_periphrastic_perfect_am_lit(self):
        from dhaturupa import trace
        res = trace("जनयाम्बभूव")
        assert len(res) >= 1
        assert res[0]["dhatu"] == "jan"
        assert res[0]["lakara"] == "liṭ"
        assert res[0]["match_type"] == "periphrastic_lit"
        assert res[0]["is_causative"] is True
        assert res[0]["auxiliary"] == "bhū"

        res_cur = trace("चोरयाञ्चकार")
        assert res_cur[0]["dhatu"] == "cur"
        assert res_cur[0]["lakara"] == "liṭ"

        res_kath = trace("कथयामास")
        assert res_kath[0]["dhatu"] == "kath"
        assert res_kath[0]["lakara"] == "liṭ"

        res_caus = trace("कारयाञ्चकार")
        assert res_caus[0]["dhatu"] == "kṛ"
        assert res_caus[0]["is_causative"] is True

    def test_trace_bhattikavya_passive_yak_and_aorist_lun(self):
        from dhaturupa import trace
        # Karmaṇi passive (yak) — including हूयते -> hu (not pūj)
        for form, expected_root in [
            ("हूयते", "hu"),
            ("क्रियते", "kṛ"),
            ("दीयते", "dā"),
            ("उच्यते", "vac"),
            ("श्रूयते", "śru"),
            ("दृश्यते", "dṛś"),
            ("गम्यते", "gam"),
        ]:
            res = trace(form)
            assert len(res) >= 1, f"no trace for {form}"
            assert res[0]["dhatu"] == expected_root, f"{form}: expected {expected_root}, got {res[0]['dhatu']}"
            assert res[0]["match_type"] == "passive_yak"

        # Bhaṭṭikāvya luṅ aorists (ciṇ passive aorist, sigmatic, root/a-aorist) + yaṇ-sandhi upasargas
        for form, expected_upa, expected_root in [
            ("प्राबोधि", "pra", "budh"),
            ("न्यस्तारि", "ni", "stṛ"),
            ("व्यजेष्टि", "vi", "ji"),
            ("अकार्षीत्", None, "kṛ"),
            ("अभूत्", None, "bhū"),
            ("अवोचत्", None, "vac"),
            ("अदात्", None, "dā"),
            ("अस्थात्", None, "sthā"),
            ("अगात्", None, "gam"),
            ("अद्राक्षीत्", None, "dṛś"),
        ]:
            res = trace(form)
            assert len(res) >= 1, f"no trace for {form}"
            assert res[0]["dhatu"] == expected_root, f"{form}: expected {expected_root}, got {res[0]['dhatu']}"
            assert res[0]["upasarga"] == expected_upa
            assert res[0]["lakara"] == "luṅ"
