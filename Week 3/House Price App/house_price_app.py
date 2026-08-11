"""
House Price Predictor - GUI App
AI & Computer Science Internship - Week 3 Practical
Online Citi Foods (Pvt) Limited

A simple, clean desktop app. The user only sees a form - no code,
no notebook, no visible backend. Under the hood it loads the
pre-trained Linear Regression model (model.pkl) and returns a prediction.

Run 'python train_model.py' once first to generate model.pkl,
then run this file.
"""

import customtkinter as ctk
import pandas as pd
import pickle
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class HousePriceApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("House Price Predictor")
        self.geometry("480x700")
        self.minsize(400, 400)
        self.resizable(True, True)

        self.model = self.load_model()

        # Everything lives inside a scrollable frame that fills the whole
        # window, so no matter how the window is resized or maximized, the
        # Predict button and result are always reachable by scrolling,
        # instead of being cut off below the visible area.
        container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=0, pady=0)

        # ---------- Header ----------
        header = ctk.CTkLabel(
            container, text="\U0001F3E0 House Price Predictor",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        header.pack(pady=(25, 5))

        subtitle = ctk.CTkLabel(
            container, text="Enter the house details below to get an estimated price",
            font=ctk.CTkFont(size=13), text_color="gray70"
        )
        subtitle.pack(pady=(0, 20))

        # ---------- Form Frame ----------
        form = ctk.CTkFrame(container, corner_radius=15)
        form.pack(padx=25, pady=10, fill="x")

        self.area_entry = self._add_field(form, "Area (sq ft)", "e.g. 2200")
        self.bedrooms_entry = self._add_field(form, "Bedrooms", "e.g. 3")
        self.bathrooms_entry = self._add_field(form, "Bathrooms", "e.g. 2")
        self.age_entry = self._add_field(form, "Age of House (years)", "e.g. 5")
        self.location_entry = self._add_field(form, "Location Score (1-10)", "e.g. 8", is_last=True)

        # ---------- Predict Button ----------
        self.predict_btn = ctk.CTkButton(
            container, text="Predict Price", height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self.predict_price
        )
        self.predict_btn.pack(pady=20, padx=25, fill="x")

        # ---------- Result ----------
        self.result_frame = ctk.CTkFrame(container, corner_radius=15, fg_color="#1f6aa5")
        self.result_frame.pack(padx=25, pady=(0, 15), fill="x")

        self.result_label = ctk.CTkLabel(
            self.result_frame, text="Estimated price will appear here",
            font=ctk.CTkFont(size=18, weight="bold"),
            wraplength=350, justify="center"
        )
        self.result_label.pack(pady=25, padx=15)

        # ---------- Status / error message ----------
        self.status_label = ctk.CTkLabel(container, text="", text_color="#ff6b6b", font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=(0, 20))

        # Pressing Enter in any field triggers the prediction, same as clicking the button
        for entry in (self.area_entry, self.bedrooms_entry, self.bathrooms_entry,
                      self.age_entry, self.location_entry):
            entry.bind("<Return>", lambda event: self.predict_price())

    def _add_field(self, parent, label_text, placeholder, is_last=False):
        label = ctk.CTkLabel(parent, text=label_text, font=ctk.CTkFont(size=13, weight="bold"))
        label.pack(anchor="w", padx=20, pady=(15, 3))
        entry = ctk.CTkEntry(parent, placeholder_text=placeholder, height=38)
        entry.pack(padx=20, pady=(0, 15 if is_last else 5), fill="x")
        return entry

    def load_model(self):
        if not os.path.exists("model.pkl"):
            # Model not trained yet - show a friendly message instead of crashing
            self.after(100, lambda: self.show_error(
                "model.pkl not found.\nRun 'python train_model.py' first."
            ))
            return None
        with open("model.pkl", "rb") as f:
            return pickle.load(f)

    def show_error(self, message):
        self.result_label.configure(text=message, text_color="#ffcccc")

    def predict_price(self):
        if self.model is None:
            self.status_label.configure(text="Model not loaded. Run train_model.py first.")
            return

        try:
            area = float(self.area_entry.get())
            bedrooms = int(self.bedrooms_entry.get())
            bathrooms = int(self.bathrooms_entry.get())
            age = int(self.age_entry.get())
            location = int(self.location_entry.get())

            if not (1 <= location <= 10):
                self.status_label.configure(text="Location score must be between 1 and 10.")
                return

        except ValueError:
            self.status_label.configure(text="Please fill in all fields with valid numbers.")
            return

        self.status_label.configure(text="")

        house = pd.DataFrame({
            "Area_sqft": [area],
            "Bedrooms": [bedrooms],
            "Bathrooms": [bathrooms],
            "Age_years": [age],
            "Location_Score": [location]
        })

        predicted_price = self.model.predict(house)[0]
        self.result_label.configure(
            text=f"Estimated Price\n\nRs. {predicted_price:,.0f}",
            text_color="white"
        )


if __name__ == "__main__":
    app = HousePriceApp()
    app.mainloop()