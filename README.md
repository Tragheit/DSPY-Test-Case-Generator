# AI QA Architect – Agentowy system do automatyzacji testów E2E

**AI QA Architect** to innowacyjne narzędzie oparte na sztucznej inteligencji, które automatyzuje proces tworzenia testów End-to-End (E2E) na podstawie wymagań biznesowych (User Stories). System wykorzystuje framework **DSPy** do optymalizacji promptów oraz architekturę **RAG (Retrieval-Augmented Generation)**, aby generować kod zgodny z istniejącymi w firmie wzorcami Page Object Model (POM).

---

## 🎯 Cel i przeznaczenie
Aplikacja przyjmuje zgłoszenie z systemu Jira (np. User Story oraz Kryteria Akceptacji). W pierwszej kolejności analizuje przypadki brzegowe i zapisuje je w formacie BDD (Gherkin: Given-When-Then). Następnie, korzystając z firmowej bazy wektorowej (RAG), pobiera dostępne metody testowe (wzorzec POM) i generuje finalny, wykonywalny kod w frameworku Playwright.

### Kontekst biznesowy
*   **Branża:** E-commerce / SaaS.
*   **Wielkość firmy:** Średnie i duże przedsiębiorstwa (500+ pracowników).
*   **Problem:** Wysoka częstotliwość wdrożeń (CI/CD), gdzie ręczne pisanie testów regresyjnych dla nowych funkcjonalności stanowi wąskie gardło.

---

## 🚀 Główne funkcje
*   **Analiza Wymagań:** Automatyczne projektowanie scenariuszy testowych (happy path oraz edge cases) na podstawie treści z Jiry.
*   **Tłumaczenie BDD:** Generowanie ustrukturyzowanych scenariuszy w formacie Gherkin (Given-When-Then).
*   **Generowanie Kodu (RAG):** Tworzenie gotowego do uruchomienia kodu testowego w Playwright (TypeScript/Java) poprzez pobieranie istniejących selektorów i metod z trwałej bazy wektorowej ChromaDB.
*   **Pełny Potok Agentowy:** Automatyczne przejście od surowego wymagania biznesowego, przez scenariusze Gherkin, aż po finalny kod testu.
*   **Trwałość Danych:** Baza wiedzy o frameworku (POM) jest zapisywana na dysku, co pozwala na jej reużywalność.
*   **Konfigurowalność:** Łatwa zmiana modeli LLM (np. GPT-4o, GPT-3.5) i poziomów logowania przez plik `.env`.

---

## 🏗️ Architektura Systemu i Promptów
Projekt nie opiera się na jednym długim prompcie, lecz na potoku (pipeline) składającym się z wyspecjalizowanych modułów zdefiniowanych jako **Signatures** w DSPy:

### 1. Projektowanie scenariuszy (TestScenarioDesigner)
Analizuje User Story i tworzy listę przypadków testowych, uwzględniając ścieżki pozytywne i negatywne.
```python
class TestScenarioDesigner(dspy.Signature):
    """Przeanalizuj wymagania biznesowe i wygeneruj listę przypadków testowych."""
    user_story = dspy.InputField(desc="Treść wymagania biznesowego oraz kryteria akceptacji z Jiry")
    test_cases = dspy.OutputField(desc="Punktowa lista scenariuszy testowych (happy path + edge cases)")
```

### 2. Tłumaczenie na format BDD (GherkinTranslator)
Formatuje przypadki testowe do standardu behawioralnego.
```python
class GherkinTranslator(dspy.Signature):
    """Przetłumacz luźne przypadki testowe na format Given-When-Then."""
    test_cases = dspy.InputField(desc="Lista przypadków testowych")
    gherkin_scenarios = dspy.OutputField(desc="Scenariusze zapisane w formacie Given-When-Then")
```

### 3. Generowanie kodu z użyciem RAG (PlaywrightGenerator)
Łączy scenariusze Gherkin z kontekstem pobranym z bazy ChromaDB.
```python
class PlaywrightGenerator(dspy.Signature):
    """Na podstawie scenariuszy Gherkin oraz metod POM z RAG, wygeneruj kod w TypeScript."""
    gherkin_scenarios = dspy.InputField(desc="Scenariusze testowe do zautomatyzowania")
    internal_pom_methods = dspy.InputField(desc="Kontekst z bazy wektorowej (RAG) - funkcje i selektory")
    reasoning = dspy.OutputField(desc="Krok po kroku: jak zmapowano kroki Gherkin na funkcje POM")
    playwright_code = dspy.OutputField(desc="Wykonywalny kod testu")
```

---

## 📈 Optymalizacja Promptów (DSPy)
Zamiast ręcznego modyfikowania instrukcji, system wykorzystuje automatyczną optymalizację narzędziową:
*   **Narzędzie:** Optymalizator `BootstrapFewShot`.
*   **Proces:** Przygotowano zbiór treningowy zawierający pary: User Story -> Poprawny kod. DSPy automatycznie generuje ścieżki rozumowania (Chain of Thought) i wstrzykuje najlepsze przykłady bezpośrednio do pod-promptów.
*   **Efekt:** "Skompilowany" program jest wysoce zoptymalizowany pod konkretny model LLM, co minimalizuje halucynacje i zwiększa precyzję kodu.

---

## 🧠 Dlaczego to podejście?
*   **Podejście modułowe:** Oddzielenie projektowania od programowania zmniejsza obciążenie poznawcze modelu.
*   **Wymuszenie myślenia (Reasoning):** Model musi najpierw zaplanować mapowanie kroków, co drastycznie redukuje błędy logiczne i składniowe.
*   **Wstrzykiwanie kontekstu (RAG):** Wykorzystanie rzeczywistych metod firmowych zapobiega zmyślaniu nieistniejących funkcji czy selektorów CSS.

---

## 🛠️ Technologia
*   **Język:** Python 3.13
*   **Framework AI:** DSPy (uproszczenie i optymalizacja pracy z LLM)
*   **Baza Wektorowa:** ChromaDB (przechowywanie fragmentów kodu POM)
*   **Modele:** OpenAI GPT (poprzez interfejs DSPy)

## 📁 Struktura Projektu
*   `dspy_demo.py` – Główny skrypt demonstrujący proces optymalizacji i generowania.
*   `models.py` – Definicje sygnatur i modułów DSPy (logika agentów).
*   `database.py` – Konfiguracja bazy wektorowej ChromaDB.
*   `config.py` – Konfiguracja środowiska i inicjalizacja modelu.
*   `optimized_qa_pipeline.json` – Skompilowany i zoptymalizowany program DSPy.
*   `output/` – Katalog zawierający artefakty wygenerowane podczas uruchomienia (scenariusze, Gherkin, kod Java).

---

## ⚙️ Instalacja i Uruchomienie
1.  **Klonowanie repozytorium:**
    ```bash
    git clone https://github.com/Tragheit/DSPY-Test-Case-Generator
    cd arisa-inteligentne-systemy-i-aplikacje-ai
    ```
2.  **Instalacja zależności:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Konfiguracja klucza API:**
    Utwórz plik `.env` na podstawie `.env_template` i wprowadź swój klucz OpenAI.
4.  **Uruchomienie demonstracji:**
    ```bash
    python dspy_demo.py
    ```
    Skrypt przeprowadzi automatyczną optymalizację na małym zbiorze treningowym, a następnie wygeneruje przykładowy kod testu. **Wszystkie wyniki (scenariusze testowe, format Gherkin oraz finalny kod Java) zostaną automatycznie zapisane w folderze `output/`.**

