import json
import os
from datetime import datetime, timedelta

FUENTE = "Contenido elaborado y revisado por el grupo (corpus ficticio con fines academicos)"
AVISO = "La información de ingredientes debe verificarse en la ficha oficial antes de informar sobre alérgenos."

# slug, nombre, categoria, ingredientes, minutos, precio, vegetariano, contiene_gluten, contiene_lacteos, nombre_en
PRODUCTOS = [
    ("hamburguesa_clasica", "Hamburguesa clásica", "hamburguesas", ["carne de res", "pan brioche", "queso cheddar", "lechuga", "tomate"], 15, 24000, False, True, True, "Classic burger"),
    ("hamburguesa_bbq", "Hamburguesa BBQ", "hamburguesas", ["carne de res", "pan brioche", "tocineta", "cebolla caramelizada", "salsa BBQ"], 18, 27000, False, True, False, "BBQ burger"),
    ("hamburguesa_vegetariana", "Hamburguesa vegetariana", "hamburguesas", ["pasta de garbanzo", "pan integral", "aguacate", "lechuga", "tomate"], 15, 23000, True, True, False, "Vegetarian burger"),
    ("pizza_margarita", "Pizza margarita", "pizzas", ["masa artesanal", "salsa de tomate", "queso mozzarella", "albahaca"], 20, 28000, True, True, True, "Margherita pizza"),
    ("pizza_hawaiana", "Pizza hawaiana", "pizzas", ["masa artesanal", "salsa de tomate", "queso mozzarella", "jamón", "piña"], 20, 31000, False, True, True, "Hawaiian pizza"),
    ("pizza_pepperoni", "Pizza pepperoni", "pizzas", ["masa artesanal", "salsa de tomate", "queso mozzarella", "pepperoni"], 20, 32000, False, True, True, "Pepperoni pizza"),
    ("pasta_carbonara", "Pasta carbonara", "pastas", ["espaguetis", "tocineta", "huevo", "queso parmesano", "pimienta negra"], 18, 29000, False, True, True, "Pasta carbonara"),
    ("pasta_bolonesa", "Pasta boloñesa", "pastas", ["espaguetis", "carne molida", "salsa de tomate", "cebolla", "zanahoria"], 18, 28000, False, True, False, "Bolognese pasta"),
    ("lasana_carne", "Lasaña de carne", "pastas", ["láminas de pasta", "carne molida", "salsa bechamel", "salsa de tomate", "queso mozzarella"], 25, 33000, False, True, True, "Beef lasagna"),
    ("ensalada_cesar", "Ensalada César", "ensaladas", ["lechuga romana", "pollo a la plancha", "crutones", "queso parmesano", "aderezo césar"], 10, 22000, False, True, True, "Caesar salad"),
    ("ensalada_mediterranea", "Ensalada mediterránea", "ensaladas", ["lechuga", "tomate cherry", "pepino", "aceitunas", "queso feta"], 8, 21000, True, False, True, "Mediterranean salad"),
    ("bandeja_paisa", "Bandeja paisa", "platos fuertes", ["fríjoles", "arroz", "carne molida", "chicharrón", "huevo frito", "plátano maduro", "aguacate", "arepa"], 25, 38000, False, False, False, "Bandeja paisa"),
    ("sancocho_gallina", "Sancocho de gallina", "sopas", ["gallina", "yuca", "plátano verde", "papa", "mazorca", "cilantro"], 40, 30000, False, False, False, "Hen sancocho soup"),
    ("ajiaco_santafereno", "Ajiaco santafereño", "sopas", ["pollo", "papa criolla", "papa pastusa", "mazorca", "guascas", "alcaparras"], 35, 32000, False, False, False, "Ajiaco soup"),
    ("empanadas_carne", "Empanadas de carne", "entradas", ["masa de maíz", "carne de res", "papa", "cebolla", "ají"], 12, 9000, False, False, False, "Beef empanadas"),
    ("arepa_queso", "Arepa con queso", "entradas", ["masa de maíz", "queso campesino", "mantequilla"], 8, 8000, True, False, True, "Arepa with cheese"),
    ("tacos_pollo", "Tacos de pollo", "platos fuertes", ["tortilla de maíz", "pollo desmechado", "cebolla", "cilantro", "limón"], 15, 26000, False, False, False, "Chicken tacos"),
    ("burrito_res", "Burrito de res", "platos fuertes", ["tortilla de harina", "carne de res", "fríjoles", "arroz", "queso"], 15, 27000, False, True, True, "Beef burrito"),
    ("salmon_plancha", "Salmón a la plancha", "platos fuertes", ["filete de salmón", "limón", "mantequilla", "vegetales salteados", "papa al vapor"], 20, 45000, False, False, True, "Grilled salmon"),
    ("pechuga_plancha", "Pechuga a la plancha", "platos fuertes", ["pechuga de pollo", "ajo", "limón", "arroz", "ensalada fresca"], 20, 29000, False, False, False, "Grilled chicken breast"),
    ("papas_fritas", "Papas fritas", "entradas", ["papa", "aceite", "sal"], 10, 10000, True, False, False, "French fries"),
    ("limonada_coco", "Limonada de coco", "bebidas", ["limón", "crema de coco", "hielo", "azúcar"], 5, 12000, True, False, False, "Coconut lemonade"),
    ("jugo_mora", "Jugo de mora", "bebidas", ["mora", "agua o leche", "azúcar", "hielo"], 5, 9000, True, False, True, "Blackberry juice"),
    ("brownie_helado", "Brownie con helado", "postres", ["chocolate", "harina", "huevo", "mantequilla", "helado de vainilla"], 10, 16000, True, True, True, "Brownie with ice cream"),
    ("cheesecake_maracuya", "Cheesecake de maracuyá", "postres", ["queso crema", "galleta", "maracuyá", "azúcar", "mantequilla"], 5, 17000, True, True, True, "Passion fruit cheesecake"),
]
P = {p[0]: p for p in PRODUCTOS}

EN = {
    "hamburguesa_clasica": (["beef patty", "brioche bun", "cheddar cheese", "lettuce", "tomato"], "burgers"),
    "hamburguesa_vegetariana": (["chickpea patty", "whole wheat bun", "avocado", "lettuce", "tomato"], "burgers"),
    "pizza_margarita": (["handmade dough", "tomato sauce", "mozzarella cheese", "basil"], "pizzas"),
    "pasta_carbonara": (["spaghetti", "bacon", "egg", "parmesan cheese", "black pepper"], "pastas"),
    "ensalada_cesar": (["romaine lettuce", "grilled chicken", "croutons", "parmesan cheese", "Caesar dressing"], "salads"),
    "bandeja_paisa": (["beans", "rice", "ground beef", "fried pork rind", "fried egg", "ripe plantain", "avocado", "arepa"], "main dishes"),
    "salmon_plancha": (["salmon fillet", "lemon", "butter", "sauteed vegetables", "steamed potato"], "main dishes"),
    "empanadas_carne": (["corn dough", "beef", "potato", "onion", "chili sauce"], "starters"),
    "limonada_coco": (["lemon", "coconut cream", "ice", "sugar"], "drinks"),
    "brownie_helado": (["chocolate", "flour", "egg", "butter", "vanilla ice cream"], "desserts"),
}

CATEGORIAS = {
    "hamburguesas": ("Se sirve caliente, recién armada y acompañada de papas fritas.", [
        "La carne se sazona con sal y pimienta y se cocina en plancha caliente por ambos lados.",
        "El pan se tuesta ligeramente para conservar su textura.",
        "Los vegetales se lavan y se cortan justo antes de armar el plato.",
        "Al final se arma por capas y se sirve de inmediato."]),
    "pizzas": ("Se sirve caliente y cortada en porciones para compartir.", [
        "La masa se estira a mano y se deja reposar unos minutos.",
        "Se extiende la salsa de tomate sobre la masa y se agregan los ingredientes.",
        "La pizza se hornea a alta temperatura hasta que el queso se derrite y los bordes se doran.",
        "Se corta en porciones antes de llevarla a la mesa."]),
    "pastas": ("Se sirve caliente en plato hondo con queso rallado al lado.", [
        "La pasta se cocina en agua con sal hasta que quede al dente.",
        "La salsa se prepara por separado en una sartén a fuego medio.",
        "La pasta se mezcla con la salsa para que absorba el sabor.",
        "El plato se termina con queso y se sirve enseguida."]),
    "ensaladas": ("Se sirve fría y recién preparada.", [
        "Las verduras se lavan y se desinfectan antes de cortarlas.",
        "Los ingredientes se cortan en trozos pequeños y se mezclan en un recipiente grande.",
        "El aderezo se agrega al final para que las hojas no se marchiten.",
        "Se sirve en un plato frío de inmediato."]),
    "platos fuertes": ("Se sirve caliente como plato principal.", [
        "Cada componente del plato se cocina por separado para controlar su punto.",
        "Las proteínas se sazonan y se cocinan hasta alcanzar el punto indicado.",
        "Los acompañamientos se calientan y se preparan al mismo tiempo.",
        "El plato se arma en la cocina y se revisa antes de salir."]),
    "sopas": ("Se sirve muy caliente en plato hondo.", [
        "Se hierve el caldo a fuego lento con la proteína principal.",
        "Se agregan los tubérculos y vegetales según su tiempo de cocción.",
        "La sopa se sazona y se deja hervir despacio hasta que espese.",
        "Se sirve caliente con el acompañamiento tradicional."]),
    "entradas": ("Se sirve caliente como entrada o para compartir.", [
        "La masa o la base se prepara con anticipación.",
        "El relleno se cocina y se deja enfriar antes de usarlo.",
        "Se fríe o se cocina en plancha hasta que quede dorado.",
        "Se escurre el exceso de grasa y se sirve de inmediato."]),
    "bebidas": ("Se sirve fría, con hielo.", [
        "Las frutas se lavan y se licúan con el líquido base.",
        "Se agrega el azúcar al gusto y se mezcla bien.",
        "Se cuela la mezcla si es necesario.",
        "Se sirve en vaso frío con hielo."]),
    "postres": ("Se sirve como postre al final de la comida.", [
        "Los ingredientes secos y húmedos se miden y se mezclan por separado.",
        "La preparación se hornea o se refrigera según la receta.",
        "Se deja reposar o enfriar antes de cortar.",
        "Se decora y se sirve en porciones individuales."]),
}


def lista(xs, y="y"):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + f" {y} " + xs[-1]


def pesos(n):
    return f"{n:,}".replace(",", ".")


def nombres(cond, en=False):
    return [p[9] if en else p[1] for p in PRODUCTOS if cond(p)]


# ---------- frases reutilizadas como pasajes fuente ----------
def f_prepara(p):
    return f"Se prepara con {lista(p[3])}."


def f_precio(p):
    return f"El precio de referencia es de {pesos(p[5])} pesos colombianos."


def f_tiempo(p):
    return f"Su tiempo de preparación aproximado es de {p[4]} minutos."


def f_faq_ing(p):
    return f"¿Qué ingredientes tiene {p[1]}? Respuesta: lleva {lista(p[3])}."


def f_faq_tiempo(p):
    return f"¿Cuánto tarda en prepararse {p[1]}? Respuesta: tarda aproximadamente {p[4]} minutos."


def f_faq_precio(p):
    return f"¿Cuánto cuesta {p[1]}? Respuesta: el precio de referencia es de {pesos(p[5])} pesos colombianos."


def f_ficha_ing(p, x):
    return f"Se usa {x} como parte de la preparación de {p[1]}."


def f_guia_tiempo(p):
    return f"{p[1]}: {p[4]} minutos."


SIN_GLUTEN_FUERTES = nombres(lambda p: not p[7] and p[2] in ("platos fuertes", "sopas"))
SIN_GLUTEN_OTROS = nombres(lambda p: not p[7] and p[2] not in ("platos fuertes", "sopas"))
F_GLUTEN_FUERTES = f"Platos fuertes y sopas sin ingredientes con gluten en la receta base: {lista(SIN_GLUTEN_FUERTES)}."
F_GLUTEN_OTROS = f"Entradas, ensaladas y bebidas sin ingredientes con gluten en la receta base: {lista(SIN_GLUTEN_OTROS)}."
F_SALA = ("Cuando un cliente informa una alergia, el mesero debe anotarla en la comanda con la palabra ALERGIA "
          "en mayúsculas y avisar en persona al jefe de cocina antes de enviar el pedido.")
F_COCINA = ("Al recibir una comanda con alergia, el jefe de cocina revisa la ficha del producto, prepara el plato "
            "con utensilios limpios y lo entrega en un plato marcado.")
F_FREIDORA = ("Las papas fritas y las empanadas se fríen en el mismo aceite, por lo que existe riesgo de "
              "contaminación cruzada y se debe informar al cliente antes de servirlas a una persona celíaca.")
F_SALA_EN = ("When a customer reports an allergy, the waiter must write the word ALLERGY in capital letters on "
             "the order ticket and tell the head chef in person before sending the order.")


# ---------- documentos por producto ----------
def texto_descripcion(p):
    serv, _ = CATEGORIAS[p[2]]
    veg = ("Según la receta base, este producto no incluye carne ni pescado." if p[6]
           else "Según la receta base, este producto incluye ingredientes de origen animal.")
    glu = ("Según la receta base, contiene gluten." if p[7]
           else "Según la receta base, no lleva ingredientes con gluten.")
    return " ".join([f"{p[1]} es uno de los productos de la categoría {p[2]} del restaurante.", f_prepara(p),
                     f"Entre sus ingredientes principales destaca {p[3][0]}.", f_tiempo(p), f_precio(p),
                     serv, veg, glu, AVISO])


def texto_ingredientes(p):
    partes = [f"Ficha de ingredientes de {p[1]}.", f"La receta base lleva {lista(p[3])}."]
    partes += [f_ficha_ing(p, x) for x in p[3]]
    partes.append("Contiene lácteos según la receta base." if p[8] else "No lleva lácteos según la receta base.")
    partes.append(f"Para retirar un ingrediente como {p[3][-1]} se debe avisar a la cocina antes de preparar el pedido.")
    partes.append(AVISO)
    return " ".join(partes)


def texto_preparacion(p):
    _, pasos = CATEGORIAS[p[2]]
    return " ".join([f"Preparación de {p[1]}.", f"El tiempo estimado de preparación es de {p[4]} minutos.",
                     f"Los ingredientes principales que se alistan son {lista(p[3])}.", *pasos,
                     "El plato se revisa antes de salir de la cocina para confirmar que está completo."])


def texto_faq(p):
    veg = ("Sí, según la receta base no incluye carne ni pescado." if p[6]
           else "No, la receta base incluye ingredientes de origen animal.")
    return " ".join([f"Preguntas frecuentes sobre {p[1]}.", f_faq_ing(p), f_faq_tiempo(p), f_faq_precio(p),
                     f"¿{p[1]} es apto para vegetarianos? Respuesta: {veg}",
                     "¿Dónde se verifican los alérgenos? Respuesta: en la ficha oficial de ingredientes del restaurante."])


def f_en_hecho(ings):
    return f"It is made with {lista(ings, 'and')}."


def texto_en(slug):
    p = P[slug]
    ings, cat = EN[slug]
    return " ".join([f"{p[9]} is one of the restaurant products in the {cat} category.", f_en_hecho(ings),
                     f"The main ingredient is {ings[0]}.", f"The approximate preparation time is {p[4]} minutes.",
                     "The dish is checked in the kitchen before it is served.",
                     "Ingredient information must be verified in the official sheet before giving allergen advice."])


# ---------- documentos largos (más de 600 tokens) ----------
def texto_politica_es():
    con_gluten = nombres(lambda p: p[7])
    lacteos = nombres(lambda p: p[8])
    veg = nombres(lambda p: p[6])
    huevo = nombres(lambda p: any("huevo" in x for x in p[3]))
    pescado = nombres(lambda p: any("salmón" in x for x in p[3]))
    parrafos = [
        "Política de alérgenos y dietas especiales. Este documento reúne las reglas que siguen el personal de sala y el "
        "personal de cocina cuando un cliente pregunta por alérgenos, intolerancias o dietas especiales. La información se "
        "basa en las recetas base de la carta y en las fichas oficiales de ingredientes. Ninguna recomendación de este "
        "documento reemplaza la confirmación de la cocina antes de aceptar un pedido.",
        "Alcance. Los alérgenos que se consultan con mayor frecuencia en el restaurante son el gluten, los lácteos, el "
        "huevo y el pescado. También son frecuentes las preguntas sobre dietas vegetarianas. Cuando un cliente menciona "
        "una alergia que no aparece en este documento, el personal la trata con el mismo cuidado y consulta la ficha "
        "completa del producto.",
        "Protocolo en sala. " + F_SALA + " El mesero no debe asegurar que un plato es seguro sin la confirmación de la "
        "cocina. Si el cliente tiene dudas, se le ofrece leer la ficha oficial de ingredientes del producto y se le "
        "explica que las recetas pueden cambiar.",
        "Gluten y enfermedad celíaca. Las personas celíacas no pueden consumir trigo, cebada ni centeno. La carta no tiene "
        "una cocina separada sin gluten, por eso se habla de platos sin ingredientes con gluten en la receta base y no de "
        "platos certificados. " + F_GLUTEN_FUERTES,
        f"Productos con gluten. Contienen gluten {lista(con_gluten)}. La Ensalada César contiene gluten por los crutones y "
        "puede pedirse sin ellos, avisando a la cocina. Estos productos no deben recomendarse a personas celíacas.",
        "Otras opciones sin gluten. " + F_GLUTEN_OTROS + " " + F_FREIDORA,
        "Protocolo en cocina. " + F_COCINA + " Si la cocina no puede garantizar la preparación, el jefe de cocina lo "
        "informa al mesero y se le ofrece al cliente otra opción de la carta.",
        f"Lácteos. Los productos con lácteos en la receta base son {lista(lacteos)}. El Jugo de mora puede prepararse "
        "en agua para evitar la leche si el cliente lo pide.",
        f"Huevo y pescado. Contienen huevo {lista(huevo)}. El único plato con pescado es {lista(pescado)}.",
        f"Opciones vegetarianas. Según las recetas base, no incluyen carne ni pescado {lista(veg)}. La Hamburguesa "
        "vegetariana se prepara en la misma plancha que las demás hamburguesas, por lo que se limpia la superficie antes "
        "de cocinarla.",
        "Actualización. Cada cambio de receta debe reflejarse en la ficha oficial y en esta política. La revisión se hace "
        "al inicio de cada mes y la aprueba el jefe de cocina. Si una ficha y esta política no coinciden, prevalece la "
        "ficha más reciente y se informa al administrador del restaurante.",
    ]
    return "\n\n".join(parrafos)


def texto_politica_en():
    con_gluten = nombres(lambda p: p[7], en=True)
    sin_gluten = nombres(lambda p: not p[7], en=True)
    lacteos = nombres(lambda p: p[8], en=True)
    parrafos = [
        "Allergen and dietary policy. This document describes the rules that front of house staff and kitchen staff follow "
        "when a customer asks about allergens, intolerances or special diets. The information is based on the base recipes "
        "of the menu and on the official ingredient sheets. No recommendation in this document replaces confirmation from "
        "the kitchen before an order is accepted.",
        "Scope. The allergens most often asked about in the restaurant are gluten, dairy, egg and fish. Questions about "
        "vegetarian diets are also common. When a customer mentions an allergy that is not covered here, staff must treat it "
        "with the same care and check the full product sheet.",
        "Front of house protocol. " + F_SALA_EN + " The waiter must never state that a dish is safe without confirmation "
        "from the kitchen. If the customer has doubts, the waiter offers the official ingredient sheet of the product.",
        f"Gluten. The restaurant has no separate gluten free kitchen. Dishes without gluten ingredients in the base recipe "
        f"are {lista(sin_gluten, 'and')}. French fries and beef empanadas are fried in the same oil, so there is a risk of "
        "cross contamination.",
        f"Products with gluten. The following products contain gluten: {lista(con_gluten, 'and')}. These products must not "
        "be recommended to people with celiac disease.",
        "Kitchen protocol. When the kitchen receives an order marked with an allergy, the head chef checks the product sheet, "
        "prepares the dish with clean utensils and sends it on a marked plate. If the kitchen cannot guarantee the "
        "preparation, the head chef tells the waiter and the customer is offered another option.",
        f"Dairy. Products with dairy in the base recipe are {lista(lacteos, 'and')}. Blackberry juice can be made with "
        "water instead of milk on request.",
        f"Egg, fish and vegetarian options. Dishes with egg are {lista(nombres(lambda p: any('huevo' in x for x in p[3]), en=True), 'and')}. "
        "The only dish with fish is the grilled salmon. According to the base recipes, the following products contain no "
        f"meat or fish: {lista(nombres(lambda p: p[6], en=True), 'and')}. The vegetarian burger is cooked on the same "
        "griddle as the other burgers, so the surface is cleaned before cooking it.",
        "Communication with customers. Staff must use simple words, avoid promising that a dish is completely free of an "
        "allergen and always explain that recipes can change. If a customer asks for a written list of ingredients, the "
        "waiter brings a printed copy of the official sheet. Any complaint related to allergens is recorded in writing on "
        "the same day and reviewed by the manager.",
        "Updates. Every recipe change must be reflected in the official sheet and in this policy. The review takes place at "
        "the beginning of each month and is approved by the head chef. If a sheet and this policy disagree, the most recent "
        "sheet prevails and the restaurant manager is informed.",
    ]
    return "\n\n".join(parrafos)


def texto_guia_cocina():
    parrafos = ["Guía de preparación de la cocina caliente. Esta guía resume el orden de trabajo de la cocina caliente, "
                "los pasos de cada familia de platos y los tiempos de referencia que se informan al cliente. Los tiempos "
                "cuentan desde que la comanda llega a la cocina hasta que el plato sale a la mesa."]
    for cat in ["hamburguesas", "pizzas", "pastas", "platos fuertes", "sopas", "entradas"]:
        prods = [p for p in PRODUCTOS if p[2] == cat]
        _, pasos = CATEGORIAS[cat]
        parrafos.append(f"Familia {cat}. " + " ".join(pasos) + " Tiempos de referencia: "
                        + " ".join(f_guia_tiempo(p) for p in prods))
    parrafos.append("Orden de salida. Cuando una mesa pide varios platos, la cocina empieza por el de mayor tiempo de "
                    "preparación para que todos salgan juntos. Las sopas se mantienen calientes en baño maría y se sirven "
                    "al final para que lleguen a la temperatura correcta.")
    parrafos.append("Limpieza. Al terminar cada turno se limpian la plancha, el horno y las freidoras. El aceite de las "
                    "freidoras se cambia cada dos días o antes si cambia de color.")
    return "\n\n".join(parrafos)


def texto_guia_bebidas_postres():
    parrafos = ["Guía de bebidas y postres. Esta guía explica cómo se preparan y se sirven las bebidas naturales y los "
                "postres de la carta, y qué debe revisar el personal antes de llevarlos a la mesa."]
    for cat in ["bebidas", "postres"]:
        prods = [p for p in PRODUCTOS if p[2] == cat]
        serv, pasos = CATEGORIAS[cat]
        parrafos.append(f"Familia {cat}. " + " ".join(pasos) + " " + serv)
        for p in prods:
            parrafos.append(f"{p[1]}. {f_prepara(p)} {f_tiempo(p)} {f_precio(p)}")
    parrafos.append("Presentación. Las bebidas se sirven en vaso frío y con pitillo de papel. Los postres se sirven en "
                    "plato pequeño, con cubierto de postre, y se llevan a la mesa solo cuando los platos fuertes ya se "
                    "retiraron. Si el cliente pide el postre para llevar, se empaca en recipiente cerrado.")
    parrafos.append("Bebidas sin azúcar. Cualquier jugo natural o limonada puede prepararse sin azúcar si el cliente lo "
                    "pide. En ese caso el mesero lo anota en la comanda y el bartender endulza solo con la fruta. Las "
                    "bebidas se preparan al momento y no se guardan de un turno a otro.")
    parrafos.append("Control de calidad. Antes de servir, el personal revisa que la bebida esté fría, que el vaso esté "
                    "limpio y que el postre tenga la porción correcta. Si un postre se ve dañado o con la decoración "
                    "incompleta, se reemplaza antes de llevarlo a la mesa. Las frutas se compran dos veces por semana y "
                    "se revisan al recibirlas.")
    parrafos.append("Conservación. Los postres refrigerados se guardan entre dos y cuatro grados y se descartan al tercer "
                    "día. El helado se mantiene congelado y se sirve justo antes de llevar el plato a la mesa.")
    return "\n\n".join(parrafos)


def texto_guia_servicio():
    return "\n\n".join([
        "Guía de servicio en sala. Esta guía describe cómo se atiende a los clientes desde que llegan al restaurante hasta "
        "que pagan la cuenta. Su objetivo es que el servicio sea ordenado y que la información que se da al cliente "
        "coincida con las fichas oficiales.",
        "Recepción. El anfitrión saluda al cliente, pregunta el número de personas y asigna una mesa disponible. Si no hay "
        "mesas libres, registra el nombre del cliente en la lista de espera y le informa el tiempo estimado.",
        "Toma del pedido. El mesero entrega la carta, explica los platos del día y responde preguntas sobre ingredientes "
        "usando las fichas oficiales. Antes de anotar el pedido pregunta si alguien en la mesa tiene alergias o sigue una "
        "dieta especial.",
        "Tiempos. El mesero informa al cliente el tiempo de preparación de los platos que tardan más de veinte minutos. Si un "
        "plato se demora más de lo previsto, el mesero avisa a la mesa y ofrece una bebida mientras espera.",
        "Entrega de platos. Los platos se sirven por la derecha y se retiran cuando todos los comensales terminan. Los platos "
        "marcados por alergia los lleva el mismo mesero que tomó el pedido.",
        "Cuenta y pago. La cuenta se entrega cuando el cliente la pide. El restaurante recibe efectivo, tarjeta débito y "
        "tarjeta crédito. La propina es voluntaria y se informa al cliente que no está incluida en el precio.",
        "Mesas grandes. Para grupos de más de ocho personas se asigna un mesero principal y uno de apoyo. El mesero "
        "principal toma todo el pedido y lo envía a la cocina en una sola comanda para que los platos salgan al mismo "
        "tiempo. Si el grupo celebra un cumpleaños, el postre se lleva al final con una vela, siempre que el cliente lo "
        "haya pedido.",
        "Pedidos para llevar. Los pedidos para llevar se registran en la caja con el nombre del cliente y la hora de "
        "recogida. La cocina empaca cada plato en recipiente cerrado y marca los que tienen alergias. El cliente revisa el "
        "pedido antes de pagar.",
        "Cierre del turno. Al final del turno cada mesero entrega sus comandas, revisa que no queden cuentas abiertas y deja "
        "su sección limpia. El administrador revisa los reclamos del día y las alertas de alérgenos registradas.",
        "Reclamos. Si un cliente presenta un reclamo, el mesero escucha, ofrece una solución inmediata y avisa al "
        "administrador. Todo reclamo relacionado con alérgenos se registra por escrito el mismo día.",
    ])


def main():
    docs = []
    base = datetime(2025, 1, 15, 10, 0, 0)

    def agregar(slug, producto, cat_menu, tipo, categoria, titulo, texto, idioma, etiquetas):
        fecha = base + timedelta(days=len(docs) * 5)
        docs.append({
            "titulo": titulo, "idioma": idioma, "fecha": fecha.isoformat(), "fuente": FUENTE, "contenido_texto": texto,
            "metadatos": {"autor": "Equipo GastroGuia", "categoria": categoria, "etiquetas": etiquetas,
                          "clave": f"{slug}:{tipo}:{idioma}", "slug": slug, "producto": producto, "tipo": tipo,
                          "categoria_menu": cat_menu}})

    for p in PRODUCTOS:
        et = [p[0].split("_")[0], p[2], "menu"]
        agregar(p[0], p[1], p[2], "descripcion", "productos", f"{p[1]}: descripción", texto_descripcion(p), "es", et)
        agregar(p[0], p[1], p[2], "ingredientes", "ingredientes", f"{p[1]}: ingredientes", texto_ingredientes(p), "es",
                et + ["ingredientes"])
        agregar(p[0], p[1], p[2], "preparacion", "preparacion", f"{p[1]}: preparación", texto_preparacion(p), "es",
                et + ["preparacion"])
        agregar(p[0], p[1], p[2], "faq", "preguntas-frecuentes", f"{p[1]}: preguntas frecuentes", texto_faq(p), "es",
                et + ["faq"])
    for slug in EN:
        p = P[slug]
        agregar(slug, p[9], EN[slug][1], "descripcion", "productos", f"{p[9]}: description", texto_en(slug), "en",
                [slug.split("_")[0], EN[slug][1], "menu"])
    largos = [
        ("politica_alergenos", "Política de alérgenos y dietas especiales", "es", texto_politica_es(), "politicas"),
        ("politica_alergenos", "Allergen and dietary policy", "en", texto_politica_en(), "politicas"),
        ("guia_cocina", "Guía de preparación de la cocina caliente", "es", texto_guia_cocina(), "guias"),
        ("guia_bebidas_postres", "Guía de bebidas y postres", "es", texto_guia_bebidas_postres(), "guias"),
        ("guia_servicio", "Guía de servicio en sala", "es", texto_guia_servicio(), "guias"),
    ]
    for slug, titulo, idioma, texto, cat in largos:
        agregar(slug, titulo, cat, "guia", cat, titulo, texto, idioma, [cat, "documento-largo"])

    textos = {d["metadatos"]["clave"]: d["contenido_texto"] for d in docs}

    def alt(*pares):
        return [{"doc": c, "texto": t} for c, t in pares]

    def k(slug, tipo, idioma="es"):
        return f"{slug}:{tipo}:{idioma}"

    hc, sal, lim = P["hamburguesa_clasica"], P["salmon_plancha"], P["limonada_coco"]
    mar, pep, san, aji = P["pizza_margarita"], P["pizza_pepperoni"], P["sancocho_gallina"], P["ajiaco_santafereno"]
    preguntas = [
        {"id": 1, "tipo": "hecho", "pregunta": "¿Qué queso lleva la hamburguesa clásica?", "idioma": None,
         "respuesta_esperada": "Queso cheddar.", "claves_respuesta": ["cheddar"],
         "pasajes": [alt((k(hc[0], "ingredientes"), f_ficha_ing(hc, "queso cheddar")),
                         (k(hc[0], "descripcion"), f_prepara(hc)), (k(hc[0], "faq"), f_faq_ing(hc)))]},
        {"id": 2, "tipo": "hecho", "pregunta": "¿Cuánto cuesta el salmón a la plancha?", "idioma": None,
         "respuesta_esperada": "45.000 pesos colombianos.", "claves_respuesta": ["45.000"],
         "pasajes": [alt((k(sal[0], "descripcion"), f_precio(sal)), (k(sal[0], "faq"), f_faq_precio(sal)))]},
        {"id": 3, "tipo": "hecho", "pregunta": "¿Qué bebida se prepara con crema de coco?", "idioma": None,
         "respuesta_esperada": "La limonada de coco.", "claves_respuesta": ["limonada"],
         "pasajes": [alt((k(lim[0], "descripcion"), f_prepara(lim)), (k(lim[0], "faq"), f_faq_ing(lim)),
                         (k("guia_bebidas_postres", "guia"), f"{lim[1]}. {f_prepara(lim)}"))]},
        {"id": 4, "tipo": "varios_parrafos", "pregunta": "¿Qué platos son aptos para celíacos?", "idioma": None,
         "respuesta_esperada": (f"Sin ingredientes con gluten en la receta base: {lista(SIN_GLUTEN_FUERTES + SIN_GLUTEN_OTROS)}. "
                                "Papas fritas y empanadas tienen riesgo de contaminación cruzada por la freidora compartida."),
         "claves_respuesta": ["sancocho", "ajiaco", "salmón", "arepa"],
         "pasajes": [alt((k("politica_alergenos", "guia"), F_GLUTEN_FUERTES)),
                     alt((k("politica_alergenos", "guia"), F_GLUTEN_OTROS)),
                     alt((k("politica_alergenos", "guia"), F_FREIDORA))]},
        {"id": 5, "tipo": "varios_parrafos", "pregunta": "¿Qué deben hacer el mesero y la cocina cuando un cliente tiene una alergia?",
         "idioma": None,
         "respuesta_esperada": "El mesero anota ALERGIA en la comanda y avisa en persona al jefe de cocina; la cocina revisa la ficha, usa utensilios limpios y entrega en plato marcado.",
         "claves_respuesta": ["ALERGIA", "jefe de cocina", "utensilios"],
         "pasajes": [alt((k("politica_alergenos", "guia"), F_SALA)), alt((k("politica_alergenos", "guia"), F_COCINA))]},
        {"id": 6, "tipo": "comparacion", "pregunta": "¿Qué es más barato, la pizza margarita o la pizza pepperoni?",
         "idioma": None, "respuesta_esperada": "La pizza margarita (28.000) es más barata que la pepperoni (32.000).",
         "claves_respuesta": ["margarita", "28.000"],
         "pasajes": [alt((k(mar[0], "descripcion"), f_precio(mar)), (k(mar[0], "faq"), f_faq_precio(mar))),
                     alt((k(pep[0], "descripcion"), f_precio(pep)), (k(pep[0], "faq"), f_faq_precio(pep)))]},
        {"id": 7, "tipo": "comparacion", "pregunta": "¿Qué tarda más en prepararse, el sancocho de gallina o el ajiaco santafereño?",
         "idioma": None, "respuesta_esperada": "El sancocho de gallina (40 minutos) tarda más que el ajiaco (35 minutos).",
         "claves_respuesta": ["sancocho", "40"],
         "pasajes": [alt((k(san[0], "descripcion"), f_tiempo(san)), (k(san[0], "faq"), f_faq_tiempo(san)),
                         (k("guia_cocina", "guia"), f_guia_tiempo(san))),
                     alt((k(aji[0], "descripcion"), f_tiempo(aji)), (k(aji[0], "faq"), f_faq_tiempo(aji)),
                         (k("guia_cocina", "guia"), f_guia_tiempo(aji)))]},
        {"id": 8, "tipo": "filtro_idioma", "pregunta": "Which dessert is served with vanilla ice cream?", "idioma": "en",
         "respuesta_esperada": "Brownie with ice cream.", "claves_respuesta": ["brownie"],
         "pasajes": [alt((k("brownie_helado", "descripcion", "en"), f_en_hecho(EN["brownie_helado"][0])))]},
        {"id": 9, "tipo": "filtro_idioma", "pregunta": "What must the waiter do when a customer reports an allergy?",
         "idioma": "en", "respuesta_esperada": "Write ALLERGY on the order ticket and tell the head chef in person before sending the order.",
         "claves_respuesta": ["ALLERGY", "head chef"],
         "pasajes": [alt((k("politica_alergenos", "guia", "en"), F_SALA_EN))]},
        {"id": 10, "tipo": "sin_respuesta", "pregunta": "¿El restaurante tiene parqueadero para clientes?", "idioma": None,
         "respuesta_esperada": "No hay información en el corpus.", "claves_respuesta": ["no hay informacion"],
         "pasajes": []},
    ]
    for q in preguntas:
        for unidad in q["pasajes"]:
            for a in unidad:
                assert a["doc"] in textos, a["doc"]
                assert a["texto"] in textos[a["doc"]], (q["id"], a)

    os.makedirs("data", exist_ok=True)
    with open("data/documentos.json", "w", encoding="utf-8") as f:
        json.dump(docs, f, ensure_ascii=False, indent=2)
    with open("data/preguntas_prueba.json", "w", encoding="utf-8") as f:
        json.dump(preguntas, f, ensure_ascii=False, indent=2)
    with open("data/imagenes_requeridas.txt", "w", encoding="utf-8") as f:
        for p in PRODUCTOS:
            f.write(f"imagenes/{p[0]}_1.jpg\nimagenes/{p[0]}_2.jpg\n")
    largos_n = sum(1 for d in docs if d["metadatos"]["tipo"] == "guia")
    print(len(docs), "documentos (", largos_n, "largos ),", len(preguntas), "preguntas con pasaje fuente,",
          len(PRODUCTOS) * 2, "imagenes requeridas")


if __name__ == "__main__":
    main()
