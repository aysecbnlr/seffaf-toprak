# Şeffaf Toprak

![Python](https://img.shields.io/badge/Python-3.10+-2F4532?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-A65D37?style=flat-square&logo=streamlit&logoColor=white)
![Folium](https://img.shields.io/badge/Folium-Interactive%20Map-3F6434?style=flat-square&logo=leaflet&logoColor=white)

My term project for the Introduction to Programming (`Programlamaya Giriş`) course at Sakarya University.

Şeffaf Toprak is a Python and map-based web application that connects small village farmers who use natural production methods with consumers looking for clean food, as well as local distributors who source products directly from those villages.

![Şeffaf Toprak Walkthrough](docs/demo.gif)

## Student Information

* Course: Introduction to Programming (`Programlamaya Giriş`)
* Name: Ayşe Çobanlar
* Student ID: B254400012

## Purpose of the Project

Small village farmers often struggle to reach buyers outside their local area without relying on large intermediaries. At the same time, consumers want to know which village their meat, milk, cheese, vegetables, and fruit actually come from and how they are produced.

I built this application to bring these sides together on a single map:
1. Consumers can easily find natural producers in their own city through an interactive map and farm cards.
2. When a selected product is not grown in the user's city, the screen does not stay empty. Instead, the system automatically shows farms in the regions where that product is produced.
3. For perishable goods such as meat, milk, and dairy products, only local distributors with cold-chain support are matched.

## Screenshots

| Interactive Map (Light Mode) | Interactive Map (Dark Mode) |
| :---: | :---: |
| ![Interactive Map Light](docs/map-light.png) | ![Interactive Map Dark](docs/map-dark.png) |
| **Producers Showcase (`Üreticiler`)** | **Producer & Distributor Portal** |
| ![Producers Showcase](docs/producers.png) | ![Auth Portal](docs/auth.png) |

**Filtered Farm Cards & Customer Reviews**

![Farm Cards and Reviews](docs/reviews.png)

## Main Features

* **Location and Product Filtering:** Users can choose their city from the left panel (defaults to Sakarya) and filter across 32 products grouped under 5 categories: Meat (`Et`), Milk (`Süt`), Dairy Products (`Süt Ürünleri`), Vegetables (`Sebze`), and Fruit (`Meyve`).
* **Smart Region Matching (`logic.py`):** If a selected product is available in the user's city, local farms appear first. For example, if Sakarya is selected and the user checks Oranges (`Portakal`) or Figs (`İncir`), the app shows farms in Antalya, Mersin, or Aydın on the map and displays a short notice at the top.
* **Interactive Map and Farm Cards (`Folium`):** Farms appear on the map with color-coded pins based on location and selection state. Clicking a pin on the map or a farm card below the map opens that farm's detail card on the right.
* **Customer Reviews:** The selected farm's detail card includes a reviews section showing its average rating, total review count, and customer feedback with reviewer names, dates, star scores, and comments. Newly registered farms with no reviews yet show a clean empty-state message.
* **Producers Showcase:** The Producers (`Üreticiler`) tab lets visitors browse all farms using search, city, and category filters, and also lists local village distributors below.
* **Cart and Delivery Options:** After adding products to the cart, users can either schedule a `0 ₺` farm pickup appointment directly with the producer or order home delivery through a local distributor who sources from that village.
* **User Roles and Notification Privacy:** Regular visitors browse as Customers and cannot see producer or distributor panels. Logging in or signing up as a Producer or Distributor shows only the pickup appointments or village sourcing orders belonging to that account.
* **Light and Dark Theme:** A theme toggle in the top navigation bar switches between a warm light theme and a dark theme.

## Technologies Used

The project avoids heavy external database setups and is written with straightforward, readable Python structures:

* **Python 3:** Core filtering, pricing, and notification logic (`logic.py`, `app.py`)
* **Streamlit:** Web interface, session state management, and custom CSS styling
* **Folium and `streamlit-folium`:** Interactive Turkey map and clickable markers
* **JSON files (`data/`):** Local storage for farms, local distributors, and routed notifications

## Project Structure

```text
seffaf-toprak/
├── .streamlit/
│   └── config.toml           # Theme and color settings
├── data/
│   ├── bildirimler.json      # Producer appointment and distributor order records
│   ├── ciftlikler.json       # Data, coordinates, products, and reviews for 15 farms
│   └── distributorler.json   # Routes and vehicle details for 8 local village distributors
├── docs/
│   ├── demo.gif              # Animated walkthrough for README
│   ├── map-light.png         # Map screen (Light Mode)
│   ├── map-dark.png          # Map screen (Dark Mode)
│   ├── producers.png         # Producers showcase grid
│   ├── auth.png              # Split-screen Producer / Distributor login
│   └── reviews.png           # Below-map farm cards and customer reviews
├── app.py                    # Streamlit UI, map rendering, and page navigation
├── logic.py                  # Filtering, pricing, and notification routing functions
├── requirements.txt          # Required Python packages
├── .gitignore
└── README.md
```

## Setup and Running Locally

You only need Python 3 installed on your computer.

1. Clone the repository and enter the project folder:
   ```bash
   git clone https://github.com/aysecbnlr/seffaf-toprak.git
   cd seffaf-toprak
   ```

2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the application:
   ```bash
   python -m streamlit run app.py
   ```
   (If `streamlit` is already on your system PATH, `streamlit run app.py` also works.)

4. Open `http://localhost:8501` in your browser.

## AI Usage Process

I used Google Antigravity while building this project, breaking the work into small steps rather than generating everything at once:

1. **Planning and Data Design:** I defined the core map-based matching idea and the local village distributor workflow, then chose JSON files over a full SQL database and created `ciftlikler.json` and `distributorler.json`.
2. **Core Logic (`logic.py`):** I implemented the region fallback search, cold-chain check for meat and dairy, price calculation, and notification routing functions using basic Python loops, dictionaries, and conditionals.
3. **UI and Map Integration (`app.py`):** I connected Folium map pin clicks with the right-hand farm detail panel, added the customer reviews section, built the Producers showcase and cart flow, and added Light/Dark mode support.
4. **Testing and Fixes:** I tested and fixed text contrast issues in dark mode, active button focus borders, broken image links, and role-based notification privacy step by step.
