1. 
Given użytkownik przegląda stronę produktu
When kliknie przycisk 'Add to cart'
Then oczekiwane jest pojawienie się pop-upa z komunikatem 'Success'

2. 
Given użytkownik posiada produkt w koszyku
When patrzy na przycisk 'Checkout'
Then oczekiwane jest przekierowanie do strony płatności

3. 
Given użytkownik jest na stronie produktu
When próbuje dodać produkt do koszyka bez kliknięcia przycisku 'Add to cart'
Then oczekiwane jest brak pojawienia się pop-upa

4. 
Given użytkownik znajduje się na stronie koszyka
When kliknie przycisk 'Checkout' bez dodania produktu
Then oczekiwane jest brak przekierowania do strony płatności