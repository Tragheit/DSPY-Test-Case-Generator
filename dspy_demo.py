import logging

import dspy
from dspy.teleprompt import BootstrapFewShot

from config import setup_dspy
from database import get_pom_collection
from models import QAArchitectPipeline


def main():
    # 1. Konfiguracja DSPy i logowania
    setup_dspy()
    logger = logging.getLogger("QA-Architect.Demo")

    # 2. Inicjalizacja bazy wektorowej (z persystencją)
    pom_collection = get_pom_collection()

    # 3. Rozbudowany zbiór treningowy (Trainset)
    # Mapujemy User Story -> Końcowy kod Java (uproszczenie dla kompilatora)
    trainset = [
        dspy.Example(
            user_story="Jako użytkownik chcę się zalogować podając błędne hasło, aby zobaczyć komunikat o błędzie.",
            java_code="public void testWrongPassword() { loginPage.navigateTo(); loginPage.fillCredentials('a@b.pl', 'wrong'); loginPage.clickLoginButton(); Assert.assertEquals('Error', loginPage.getErrorMessage()); }",
            required_keywords=["@Test", "navigateTo", "fillCredentials", "getErrorMessage"]
        ).with_inputs("user_story"),

        dspy.Example(
            user_story="Jako zalogowany użytkownik chcę widzieć stronę główną po poprawnym logowaniu.",
            java_code="public void testLoginSuccess() { loginPage.navigateTo(); loginPage.fillCredentials('admin', 'admin'); loginPage.clickLoginButton(); Assert.assertTrue(dashboardPage.isWelcomeHeaderVisible()); }",
            required_keywords=["@Test", "isWelcomeHeaderVisible", "Assert.assertTrue"]
        ).with_inputs("user_story"),

        dspy.Example(
            user_story="Jako admin chcę zablokować konto użytkownika po 3 błędnych próbach logowania.",
            java_code="public void testAccountLockout() { for(int i=0; i<3; i++) { loginPage.fillCredentials('u@b.pl', 'x'); loginPage.clickLoginButton(); } Assert.assertTrue(loginPage.getErrorMessage().contains('blocked')); }",
            required_keywords=["@Test", "fillCredentials", "clickLoginButton", "blocked"]
        ).with_inputs("user_story"),

        dspy.Example(
            user_story="Jako użytkownik chcę zresetować hasło, jeśli go zapomniałem.",
            java_code="public void testPasswordReset() { loginPage.navigateTo(); page.click('#forgot-pass'); page.fill('#email', 'u@b.pl'); page.click('#reset-btn'); }",
            required_keywords=["@Test", "navigateTo", "click", "fill"]
        ).with_inputs("user_story")
    ]

    def java_code_metric(example, pred, trace=None):
        generated_code = getattr(pred, 'java_code', '')
        # Sprawdzamy czy kod zawiera wymagane słowa kluczowe
        success = all(keyword in generated_code for keyword in example.required_keywords)
        return success

    # 4. Optymalizacja (DSPy Teleprompter)
    logger.info("Rozpoczynam automatyczną optymalizację promptów (Kompilacja DSPy)...")
    teleprompter = BootstrapFewShot(
        metric=java_code_metric,
        max_bootstrapped_demos=3,
        max_labeled_demos=3
    )

    ai_tester = QAArchitectPipeline(pom_collection)

    # Kompilacja całego potoku
    optimized_tester = teleprompter.compile(student=ai_tester, trainset=trainset)
    logger.info("Kompilacja zakończona sukcesem!")

    # 5. Testowanie na nowym wymaganiu biznesowym
    user_story_new = """
    User Story: Jako klient sklepu chcę dodać produkt do koszyka i przejść do płatności.
    Kryteria akceptacji:
    - Przycisk 'Add to cart' jest aktywny.
    - Po kliknięciu pojawia się popup 'Success'.
    - Przycisk 'Checkout' przekierowuje do strony płatności.
    """

    logger.info(f"Uruchamiam generowanie dla User Story: {user_story_new.strip()}")
    result = optimized_tester(user_story=user_story_new)

    # 6. Zapisywanie wyników do folderu output
    from pathlib import Path
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    # Zapisywanie poszczególnych etapów do plików
    (output_dir / "1_test_scenarios.txt").write_text(result.test_cases, encoding="utf-8")
    (output_dir / "2_gherkin_scenarios.feature").write_text(result.gherkin_scenarios, encoding="utf-8")
    (output_dir / "3_reasoning.txt").write_text(result.reasoning, encoding="utf-8")
    (output_dir / "4_final_test.java").write_text(result.java_code, encoding="utf-8")

    print("\n" + "=" * 60)
    print("WYNIKI ZOSTAŁY ZAPISANE DO FOLDERU 'output/'")
    print(f"- Scenariusze testowe: {output_dir / '1_test_scenarios.txt'}")
    print(f"- Gherkin: {output_dir / '2_gherkin_scenarios.feature'}")
    print(f"- Kod Java: {output_dir / '4_final_test.java'}")
    print("=" * 60 + "\n")

    # 7. Zapisanie skompilowanego modelu
    optimized_tester.save("optimized_qa_pipeline.json")
    logger.info("Zapisano zoptymalizowany model do pliku optimized_qa_pipeline.json")


if __name__ == "__main__":
    main()
