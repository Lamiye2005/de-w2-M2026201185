# Addım 1: 3 şübhəli məqam

1. Ardıcıllıq (city): müştərilərdə 4 şəhər 11 müxtəlif yazılışla verilib (məs. Bakı üçün "Bakı" 135, "baki" 152, "BAKU" 143, " Bakı " 122).
2. Ardıcıllıq (status): "completed" 15455 və "Completed" 15339 ayrı say olunur, əslində eyni statusdur.
3. Tamlıq: orders.amount-da 192 boş dəyər (0.31%), customers.email-də 102 boş dəyər (4.62%). Əlavə: order_date mətn tipində oxunub.
