
# 🧳 Agentic AI Travel Bot Assistant

TravelBot is an AI-powered assistant that helps you with flight information and visa/refund policy queries. It uses Google Gemini and LangChain to understand your questions and give smart, human-like answers.

## ✨ What It Can Do

* 🔍 Find flight details like price, date, and airline
  *Example:* “What’s the price of a flight from Dubai to Tokyo?”
* ✈️ Show available airlines between two cities
  *Example:* “Which airlines fly from Dubai to Tokyo?”
* 🛂 Answer visa and refund questions
  *Example:* “Can I cancel a non-refundable ticket?”

## ⚙️ How It Works

* Uses **Gemini 2.0 Flash** model from Google for smart responses
* Loads flight data from a `flights.json` file
* Loads visa/refund policy from a `knowledge_base.md` file
* Embeds documents using **FAISS** for fast retrieval
* Uses **LangChain Tools + Agent** to switch between flight and visa logic automatically
* Has a clean **Streamlit UI** for asking questions

## 🧪 How to Run

1. Clone this repo
2. Add your **Gemini API key** at the top of the script
3. Make sure you have:

   * `flights.json` (your dummy flight data)
   * `knowledge_base.md` (your visa/refund info)
4. Run the app with:

```bash
python -m streamlit run app.py
```

## 📌 Example Q\&A

**Q:** *What is the price of a flight from Dubai to Tokyo?*
**A:** ✈️ Turkish Airlines – 💸 \$950 on 📅 2024-08-15
✈️ Emirates – 💸 \$880 on 📅 2024-08-14

**Q:** *Can I cancel a non-refundable ticket?*
**A:** 📌 Non-refundable tickets are not eligible for cancellation or refund unless otherwise stated by the airline.

