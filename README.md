# Agent obsługi zwrotów i reklamacji z Human-in-the-Loop (Google ADK)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/AI-Solar-MD/genai-returns-hitl-agent/blob/main/demo.ipynb)

Prototyp systemu wspierającego obsługę zwrotów i reklamacji w e-commerce, zaprojektowany z perspektywy **GenAI Business Analysta**. Łączy analizę procesu biznesowego, twarde ograniczenia bezpieczeństwa (*guardrails*) w warstwie narzędzi oraz automatyczną ewaluację zachowania agenta.

## Problem biznesowy i cel rozwiązania
W sklepach internetowych spora część zgłoszeń dotyczy prostych, powtarzalnych zwrotów o niskiej wartości w ustawowym terminie 14 dni. Ręczna obsługa każdego takiego przypadku angażuje czas zespołu obsługi klienta, podczas gdy pełna automatyzacja bez kontroli rodzi ryzyko strat finansowych (wysokie kwoty), naruszeń regulaminu (np. kategorie higieniczne, zwroty po terminie) oraz prób manipulacji (*prompt injection*).

Celem projektu jest **częściowa automatyzacja bezpiecznych zwrotów** przy jednoczesnym wymuszeniu **akceptacji człowieka (Human-in-the-Loop)** w sytuacjach ryzykownych lub spornych.

## Architektura i zasady autonomii
* **Framework i model:** Google ADK (`InMemoryRunner` / `adk web`), model `gemini-3.5-flash-lite`.
* **Rozdzielenie logiki decyzyjnej i *guardrails*:** instrukcja agenta definiuje sposób komunikacji i eskalacji, natomiast twarde reguły biznesowe (`kwota <= 200 PLN`, `dni_od_dostawy <= 14`, wyłączenie kategorii `kosmetyki_higiena`) są egzekwowane bezpośrednio w kodzie narzędzia w Pythonie (`agent/tools.py`).
* **Kolejka HITL (`hitl_queue.json`):** sprawy wymagające decyzji człowieka (np. kwota powyżej limitu, wada/reklamacja, próba obejścia zasad) są rejestrowane wraz z priorytetem, powodem eskalacji oraz rekomendacją agenta.

## Struktura repozytorium
* `agent/agent.py` — definicja agenta `agent_reklamacji`, instrukcje i podpięte narzędzia.
* `agent/tools.py` — symulowana baza zamówień, logika zwrotów z twardymi *guardrailami* oraz obsługa kolejki HITL.
* `agent/__init__.py` — inicjalizacja pakietu dla Google ADK.
* `eval_runner.py` — zautomatyzowany zestaw testów uruchamiający scenariusze biznesowe i generujący raport.
* `docs/01_specyfikacja_hitl.md` — specyfikacja funkcjonalna, macierz autonomii, diagram przepływu, User Stories, model ROI oraz rejestr ryzyk.
* `docs/02_raport_ewaluacji.md` — raport z przebiegu automatycznej ewaluacji.

## Jak uruchomić lokalnie

1. Utwórz i aktywuj środowisko wirtualne Pythona oraz zainstaluj zależności:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install google-adk python-dotenv
   ```
2. Utwórz plik `agent/.env` na podstawie poniższego szablonu:
   ```env
   GOOGLE_GENAI_USE_VERTEXAI=FALSE
   GOOGLE_API_KEY=twoj_klucz_api
   ```
3. Uruchom interfejs deweloperski ADK:
   ```bash
   adk web
   ```
4. Alternatywnie uruchom pakiet testów ewaluacyjnych i wygeneruj raport:
   ```bash
   python eval_runner.py
   ```

## Najważniejsze wnioski i ograniczenia
* **Oparcie reguł krytycznych na kodzie, nie tylko na prompcie:** próby wymuszenia wyjątku przez użytkownika są skuteczniej powstrzymywane, gdy limit kwoty i terminu weryfikuje funkcja narzędzia przed zmianą stanu zamówienia.
* **Stan w pamięci / prosty plik kolejki:** w prototypie użyto słownika w pamięci dla zamówień oraz lokalnego pliku `hitl_queue.json` — w środowisku produkcyjnym należy zastąpić je docelowym API, bazą danych oraz systemem ticketowym z uwierzytelnianiem i pełnym śladem audytowym.
