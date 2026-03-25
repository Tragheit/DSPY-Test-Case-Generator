import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertTrue;

public class CartTest extends TestBase {

    @Test
    public void testAddToCartSuccessPopup() {
        ProductPage productPage = new ProductPage(page);
        productPage.navigateTo();

        productPage.clickAddToCartButton();
        assertTrue(productPage.isAddToCartSuccessPopupDisplayed());
    }

    @Test
    public void testRedirectToPaymentPage() {
        CartPage cartPage = new CartPage(page);
        cartPage.navigateTo();

        cartPage.clickCheckoutButton();
        assertDoesNotThrow(() -> cartPage.goToPaymentPage());
    }

    @Test
    public void testNoPopupWithoutAddingToCart() {
        ProductPage productPage = new ProductPage(page);
        productPage.navigateTo();

        productPage.goToCartDirectly();
        assertTrue(productPage.isAddToCartSuccessPopupNotDisplayed());
    }

    @Test
    public void testNoRedirectWithoutAddingProduct() {
        CartPage cartPage = new CartPage(page);
        cartPage.navigateTo();

        cartPage.clickCheckoutButton();
        assertDoesNotThrow(() -> cartPage.notRedirectedToPaymentPage());
    }
}