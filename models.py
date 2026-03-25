import dspy
import logging

logger = logging.getLogger("QA-Architect.Models")

# ==========================================
# DEFINICJE SYGNATUR DSPy
# ==========================================

class TestScenarioDesigner(dspy.Signature):
    """Przeanalizuj wymagania biznesowe i wygeneruj listę przypadków testowych. Uwzględnij ścieżki pozytywne oraz negatywne/brzegowe."""
    
    user_story = dspy.InputField(desc="Treść wymagania biznesowego oraz kryteria akceptacji z Jiry")
    test_cases = dspy.OutputField(desc="Punktowa lista scenariuszy testowych (happy path + edge cases)")

class GherkinTranslator(dspy.Signature):
    """Przetłumacz luźne przypadki testowe na ustrukturyzowany format behawioralny (BDD)."""
    
    test_cases = dspy.InputField(desc="Lista przypadków testowych")
    gherkin_scenarios = dspy.OutputField(desc="Scenariusze zapisane w formacie Given-When-Then")

class PlaywrightJavaGenerator(dspy.Signature):
    """Generuj gotowy do uruchomienia kod testowy E2E w Java (Playwright + JUnit) na podstawie scenariuszy Gherkin i dostępnych metod Page Object Model."""

    gherkin_scenarios = dspy.InputField(desc="Scenariusze testowe w formacie BDD (Given-When-Then)")
    pom_context = dspy.InputField(desc="Pobrane z bazy wektorowej metody frameworka w Javie")

    reasoning = dspy.OutputField(desc="Krok po kroku: jak zmapowano kroki Gherkin na pobrane metody Java")
    java_code = dspy.OutputField(desc="Czysty kod testu w Java korzystający z podanych klas POM")


# ==========================================
# DEFINICJA MODUŁU / AGENTA DSPy
# ==========================================

class QAArchitectPipeline(dspy.Module):
    def __init__(self, vector_db_collection):
        super().__init__()
        self.collection = vector_db_collection
        
        # Inicjalizacja pod-agentów z wymuszonym rozumowaniem (Chain of Thought)
        self.designer = dspy.ChainOfThought(TestScenarioDesigner)
        self.translator = dspy.ChainOfThought(GherkinTranslator)
        self.generator = dspy.ChainOfThought(PlaywrightJavaGenerator)

    def forward(self, user_story):
        try:
            logger.info("Etap 1: Projektowanie scenariuszy...")
            design_res = self.designer(user_story=user_story)
            
            logger.info("Etap 2: Tłumaczenie na format BDD (Gherkin)...")
            gherkin_res = self.translator(test_cases=design_res.test_cases)
            
            logger.info("Etap 3: Pobieranie wiedzy z ChromaDB (RAG)...")
            search_results = self.collection.query(
                query_texts=[gherkin_res.gherkin_scenarios],
                n_results=2
            )
            
            retrieved_context = "\n\n".join(search_results['documents'][0])
            if not retrieved_context:
                logger.warning("Brak dopasowań w bazie POM. Model spróbuje wygenerować kod bez kontekstu.")

            logger.info("Etap 4: Generowanie kodu Java...")
            prediction = self.generator(
                gherkin_scenarios=gherkin_res.gherkin_scenarios,
                pom_context=retrieved_context
            )
            
            # Walidacja wyniku
            if len(prediction.java_code) < 10:
                logger.error("Wygenerowany kod jest podejrzanie krótki.")
                
            # Zwracamy wszystkie wyniki pośrednie i końcowe jako dspy.Prediction
            return dspy.Prediction(
                test_cases=design_res.test_cases,
                gherkin_scenarios=gherkin_res.gherkin_scenarios,
                reasoning=prediction.reasoning,
                java_code=prediction.java_code
            )
            
        except Exception as e:
            logger.error(f"Błąd w potoku QAArchitect: {e}")
            raise
