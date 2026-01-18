import streamlit as st
from supabase import create_client, Client

# --- KONFIGURACJA POŁĄCZENIA ---
# Dane pobierane ze Streamlit Secrets dla bezpieczeństwa
url: str = st.secrets["SUPABASE_URL"]
key: str = st.secrets["SUPABASE_KEY"]
supabase: Client = create_client(url, key)

st.set_page_config(page_title="Zarządzanie Magazynem", layout="wide")
st.title("📦 System Zarządzania Produktami")

# --- FUNKCJE POMOCNICZE ---
def get_categories():
    response = supabase.table("kategorie").select("*").execute()
    return response.data

def get_products():
    # Pobieramy produkty wraz z nazwą kategorii dzięki relacji
    response = supabase.table("produkty").select("*, kategorie(nazwa)").execute()
    return response.data

# --- SIDEBAR: KATEGORIE ---
st.sidebar.header("📁 Kategorie")

# Dodawanie kategorii
with st.sidebar.expander("Dodaj nową kategorię"):
    cat_name = st.text_input("Nazwa kategorii")
    cat_desc = st.text_area("Opis")
    if st.button("Zapisz kategorię"):
        if cat_name:
            supabase.table("kategorie").insert({"nazwa": cat_name, "opis": cat_desc}).execute()
            st.success("Dodano kategorię!")
            st.rerun()

# Usuwanie kategorii
categories = get_categories()
if categories:
    st.sidebar.subheader("Usuń kategorię")
    cat_to_delete = st.sidebar.selectbox("Wybierz kategorię do usunięcia", categories, format_func=lambda x: x['nazwa'])
    if st.sidebar.button("Usuń kategorię", help="Uwaga: Może to spowodować błąd, jeśli produkty są przypisane!"):
        supabase.table("kategorie").delete().eq("id", cat_to_delete['id']).execute()
        st.sidebar.warning(f"Usunięto: {cat_to_delete['nazwa']}")
        st.rerun()

# --- GŁÓWNY PANEL: PRODUKTY ---
col1, col2 = st.columns([1, 2])

with col1:
    st.header("➕ Dodaj Produkt")
    with st.form("product_form"):
        nazwa = st.text_input("Nazwa produktu")
        liczba = st.number_input("Liczba", min_value=0, step=1)
        cena = st.number_input("Cena", min_value=0.0, step=0.01)
        
        # Wybór kategorii z listy pobranej z bazy
        cat_options = {c['nazwa']: c['id'] for c in categories}
        wybrana_kat = st.selectbox("Kategoria", options=list(cat_options.keys()))
        
        submitted = st.form_submit_button("Dodaj produkt")
        if submitted:
            if nazwa and wybrana_kat:
                new_prod = {
                    "nazwa": nazwa,
                    "liczba": liczba,
                    "cena": cena,
                    "kategoria_id": cat_options[wybrana_kat]
                }
                supabase.table("produkty").insert(new_prod).execute()
                st.success("Produkt dodany!")
                st.rerun()

with col2:
    st.header("📋 Lista Produktów")
    products = get_products()
    
    if products:
        for p in products:
            # Wyświetlanie karty produktu z przyciskiem usuwania
            with st.container(border=True):
                c_a, c_b = st.columns([3, 1])
                with c_a:
                    st.write(f"**{p['nazwa']}**")
                    st.caption(f"Kategoria: {p['kategorie']['nazwa']} | Ilość: {p['liczba']} | Cena: {p['cena']} zł")
                with c_b:
                    if st.button("Usuń", key=f"del_{p['id']}"):
                        supabase.table("produkty").delete().eq("id", p['id']).execute()
                        st.rerun()
    else:
        st.info("Brak produktów w bazie.")
