import os
import chromadb
import logging

def get_pom_collection():
    logger = logging.getLogger("QA-Architect.DB")
    
    # Konfiguracja ścieżki do bazy z .env
    db_path = os.getenv("CHROMA_DB_PATH", "./chroma_db")
    
    # Tworzymy klienta z persystencją na dysku
    chroma_client = chromadb.PersistentClient(path=db_path)
    
    # Pobieramy lub tworzymy kolekcję
    collection_name = "playwright_java_pom"
    
    try:
        # Próbujemy pobrać kolekcję, jeśli już istnieje
        pom_collection = chroma_client.get_collection(name=collection_name)
        logger.info(f"Pobrano istniejącą kolekcję: {collection_name}")
    except (ValueError, Exception):
        # Tworzymy nową kolekcję, jeśli nie istnieje
        logger.info(f"Tworzenie nowej kolekcji: {collection_name}")
        pom_collection = chroma_client.create_collection(name=collection_name)

        # Fikcyjne fragmenty frameworka (Page Object Model) w Javie
        java_pom_snippets = [
            """
            // Plik: LoginPage.java
            public class LoginPage {
                private final Page page;
                public LoginPage(Page page) { this.page = page; }

                public void navigateTo() { page.navigate("/login"); }
                public void fillCredentials(String email, String password) {
                    page.fill("#email-input", email);
                    page.fill("#password-input", password);
                }
                public void clickLoginButton() { page.click("#login-submit"); }
                public String getErrorMessage() { return page.locator(".alert-error").textContent(); }
            }
            """,
            """
            // Plik: DashboardPage.java
            public class DashboardPage {
                private final Page page;
                public DashboardPage(Page page) { this.page = page; }

                public boolean isWelcomeHeaderVisible() { 
                    return page.isVisible("h1.welcome-header"); 
                }
            }
            """
        ]

        # Dodajemy nasze "firmowe" metody do bazy wektorowej
        pom_collection.add(
            documents=java_pom_snippets,
            metadatas=[{"file": "LoginPage.java"}, {"file": "DashboardPage.java"}],
            ids=["pom_1", "pom_2"]
        )
    
    return pom_collection
