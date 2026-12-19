# Guide Power BI : Olist BI (≈ 1 h)

But : construire `Olist_BI.pbix` (3 pages) à partir du modèle en étoile déjà préparé.

## 0. Préparer les données (2 min)
1. Dézipper `olist_star_schema.zip` dans `D:\ClaudeIA\Videos\Olist_BI\data\`.
   Tu obtiens 7 fichiers : `fact_orders`, `fact_order_items`, `dim_customer`, `dim_product`, `dim_seller`, `dim_state`, `dim_date`.

## 1. Importer (5 min)
1. Power BI Desktop → **Obtenir les données → Texte/CSV**, une fois par fichier (7 tables), en cliquant **Transformer les données**.
2. Dans Power Query, vérifier les types :
   - `order_date` et `dim_date[date]` → **Date**
   - `payment_value`, `item_value`, `freight_value`, `price`, `review_score`, `delivery_days`, `days_vs_estimate` → **Nombre décimal**
   - `is_late`, `is_delivered`, `is_first_order` → **Nombre entier**
   - Paramètres régionaux : si les décimales arrivent fausses, **Utiliser les paramètres régionaux → Anglais (États-Unis)**.
3. **Fermer et appliquer**.

## 2. Modèle (5 min) — vue Modèle
| De (plusieurs) | Vers (un) | Colonnes |
|---|---|---|
| fact_orders | dim_date | order_date → date |
| fact_orders | dim_customer | customer_unique_id |
| dim_customer | dim_state | customer_state → state |
| fact_order_items | dim_product | product_id |
| fact_order_items | dim_seller | seller_id |
| fact_order_items | dim_date | order_date → date (inactive si Power BI le propose) |
| fact_order_items | fact_orders | order_id (filtre unique, fact_orders → items) |

- Marquer `dim_date` comme **table de dates** (clic droit → Marquer comme table de dates → `date`).
- Trier `dim_date[month]` par `month_num`.

## 3. Mesures (10 min)
Accueil → **Entrer des données** → table vide `_Measures`. Copier chaque mesure de `measures.dax`.
Formats : Revenue / AOV en devise **R$**, les « % » en pourcentage 1 décimale, Avg Rating 2 décimales.

**Contrôle** (toutes années, sans filtre) — si tes chiffres diffèrent, un type est faux :
- Revenue ≈ **R$15,42M** · Delivered Orders **96 478** · Avg Rating **4,16** · Late % **8,1 %**
- Rating Late **2,57** / Rating On Time **4,29** · Repeat Customer % **3,0 %**

## 4. Thème
Affichage → Thèmes → **Parcourir** → `olist_theme.json`.

## 5. Pages
**Page 1 — Executive overview**
- Segments (slicers) en haut : `dim_date[year]`, `dim_state[region]`.
- 6 cartes : Revenue, Delivered Orders, Avg Order Value, Avg Rating, Late %, Repeat Customer %.
- Graphique en courbes : axe `dim_date[year_month]`, valeur Revenue (filtre visuel : 2017-01 à 2018-08). Info-bulle : Revenue MoM %.
- Barres horizontales : `dim_product[category]` × Product Revenue, filtre Top N = 8.

**Page 2 — Delivery & satisfaction** (la page clé de la vidéo)
- Histogramme : axe `fact_orders[is_late]` (renommer 0 = On time, 1 = Late via une colonne calculée), valeur Avg Rating + Bad Review %.
- Histogramme : `dim_customer[customer_state]` × Avg Delivery Days, trié décroissant, couleur conditionnelle par Late %.
- Carte (Map) : `customer_state` (catégorie de données = État ou province, ajoute « , Brazil »), taille = Delivered Orders.
- Nuage de points : par état, X = Avg Delivery Days, Y = Avg Rating.

**Page 3 — Customers & sellers**
- Cartes : Customers, Repeat Customers, Repeat Customer %.
- Tableau des vendeurs : `seller_id`, Product Revenue, Seller Rating, Category Rank → mise en forme conditionnelle (rouge si Seller Rating < 4).
- Anneau : `fact_orders[payment_type]` × Delivered Orders.

## 6. Finitions
- Titres de visuels = la conclusion (ex. « Late orders lose 1.7 stars »).
- Bouton de navigation entre pages.
- Enregistrer `Olist_BI.pbix`, exporter **PDF** (Fichier → Exporter) et 3 captures PNG pour GitHub (`docs/powerbi_page1.png`, …).
- Optionnel : **Publier sur le web** (Power BI Service, compte pro/étudiant requis) pour un lien public.
