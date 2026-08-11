
import customtkinter as ctk
import requests

# ----------------------------
# CONFIG
# ----------------------------
API_KEY = "a19303f43db94aad904f98b5d0455d6b"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ----------------------------------------------------------
# Country -> trusted news domains map
# Add more countries/domains here any time you like.
# ----------------------------------------------------------
COUNTRY_DOMAINS = {
    "pakistan": "dawn.com,tribune.com.pk,thenews.com.pk",
    "us": "nytimes.com,cnn.com,foxnews.com,apnews.com",
    "usa": "nytimes.com,cnn.com,foxnews.com,apnews.com",
    "united states": "nytimes.com,cnn.com,foxnews.com,apnews.com",
    "uk": "bbc.co.uk,theguardian.com,independent.co.uk",
    "united kingdom": "bbc.co.uk,theguardian.com,independent.co.uk",
    "india": "ndtv.com,timesofindia.indiatimes.com,hindustantimes.com",
    "canada": "cbc.ca,globalnews.ca,ctvnews.ca",
    "australia": "abc.net.au,news.com.au,smh.com.au",
    "germany": "dw.com,spiegel.de",
    "uae": "gulfnews.com,khaleejtimes.com",
    "saudi arabia": "arabnews.com,saudigazette.com.sa",
}


def normalize_country(user_input: str) -> str:
    """Lowercase and strip whitespace so lookups match regardless of casing."""
    return user_input.strip().lower()


def get_news():
    """Fetch news for the country typed in the entry box and update the UI."""
    country_input = country_entry.get().strip()

    if not country_input:
        result_label.configure(text="Please enter a country name.", text_color="orange")
        return

    result_label.configure(text="Fetching news...", text_color="white")
    app.update_idletasks()

    country_key = normalize_country(country_input)
    fallback_used = False

    def build_domain_url():
        domains = COUNTRY_DOMAINS[country_key]
        return (
            f"https://newsapi.org/v2/everything"
            f"?domains={domains}"
            f"&sortBy=publishedAt"
            f"&apiKey={API_KEY}"
        )

    def build_fallback_url():
        return (
            f"https://newsapi.org/v2/everything"
            f"?qInTitle={country_input}"
            f"&language=en"
            f"&sortBy=publishedAt"
            f"&apiKey={API_KEY}"
        )

    if country_key in COUNTRY_DOMAINS:
        url = build_domain_url()
        source_note = f"Sources: {country_input.title()}-based outlets"
    else:
        url = build_fallback_url()
        source_note = f"No dedicated sources mapped yet — searched headlines mentioning '{country_input}'"
        fallback_used = True

    try:
        response = requests.get(url, timeout=10)
    except requests.exceptions.ConnectionError:
        result_label.configure(
            text="No internet connection. Please check your network.",
            text_color="red"
        )
        return
    except requests.exceptions.Timeout:
        result_label.configure(
            text="Request timed out. Try again.",
            text_color="red"
        )
        return

    # If the domain-restricted search came back empty, automatically retry
    # with the broader title-search instead of just giving up.
    if response.status_code == 200 and not response.json().get("articles") and not fallback_used:
        url = build_fallback_url()
        source_note = f"No recent articles from mapped {country_input.title()} sources — showing broader results instead"
        try:
            response = requests.get(url, timeout=10)
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            result_label.configure(text="Network issue during fallback search. Try again.", text_color="red")
            return

    if response.status_code == 200:
        data = response.json()
        articles = data.get("articles", [])

        if not articles:
            result_label.configure(
                text=f"No articles found for '{country_input}'. Try a different country.",
                text_color="red"
            )
            return

        # Build the display text: title, source, url for top 5 articles
        lines = [f"Top news for {country_input.title()}", source_note, ""]
        for i, article in enumerate(articles[:5], start=1):
            lines.append(f"{i}. {article['title']}")
            lines.append(f"   Source: {article['source']['name']}")
            lines.append("")

        result_textbox.configure(state="normal")
        result_textbox.delete("1.0", "end")
        result_textbox.insert("1.0", "\n".join(lines))
        result_textbox.configure(state="disabled")
        result_label.configure(text="")

    elif response.status_code == 401:
        result_label.configure(text="Invalid API key. Check your API_KEY value.", text_color="red")
    else:
        result_label.configure(text=f"Error {response.status_code}: Something went wrong.", text_color="red")


def on_enter_key(event):
    """Allow pressing Enter in the input box to trigger the search."""
    get_news()


# ----------------------------
# GUI LAYOUT
# ----------------------------
app = ctk.CTk()
app.title("Country News App")
app.geometry("500x550")
app.resizable(False, False)

title_label = ctk.CTkLabel(app, text="Country News App", font=("Arial", 24, "bold"))
title_label.pack(pady=(25, 15))

country_entry = ctk.CTkEntry(app, placeholder_text="Enter country name (e.g. Pakistan)", width=340, height=40)
country_entry.pack(pady=10)
country_entry.bind("<Return>", on_enter_key)  # Enter key also triggers search

search_button = ctk.CTkButton(app, text="Get News", command=get_news, width=200, height=40)
search_button.pack(pady=10)

result_label = ctk.CTkLabel(app, text="", font=("Arial", 13))
result_label.pack(pady=(5, 5))

result_textbox = ctk.CTkTextbox(app, width=440, height=340, font=("Arial", 12))
result_textbox.pack(pady=10)
result_textbox.configure(state="disabled")

app.mainloop()