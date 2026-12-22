# Football Trading Analytics — Free Personal Edition

## Android-এ ব্যবহার
সবচেয়ে সহজ উপায় হলো Streamlit Community Cloud-এ নিজের private GitHub repository থেকে deploy করা।
1. ZIP extract করুন।
2. GitHub-এ নতুন repository তৈরি করে `app.py` ও `requirements.txt` আপলোড করুন.
3. https://share.streamlit.io/ এ GitHub দিয়ে sign in করুন.
4. Create app → repository → `app.py` নির্বাচন করে Deploy করুন.
5. Android Chrome-এ তৈরি হওয়া URL খুলুন; চাইলে Add to Home screen দিন.

## API key
API-Football: https://www.api-football.com/ থেকে account/key নিন।
Streamlit Cloud app-এর Settings → Secrets-এ key সংরক্ষণ করতে পারেন:
API_FOOTBALL_KEY = "your_key"
বর্তমান app sidebar-এ key paste করেও fixtures request করা যায়। Public repo-তে key কখনো রাখবেন না।

## গুরুত্বপূর্ণ সীমাবদ্ধতা
- Dashboard-এর probability engine স্বাধীন Poisson score model; λ (Expected Goals) আপনাকে নির্ভরযোগ্য ডেটা থেকে দিতে হবে।
- API fixture তালিকা আনে; স্বয়ংক্রিয়ভাবে λ বা সব odds পূরণ করে না।
- Asian Handicap EV-তে quarter-line split ও settlement বিবেচনা করা হয়েছে; বাস্তব ব্যবহারের আগে বিভিন্ন handicap ও score case দিয়ে যাচাই করুন।
- Free hosting/API limits ও provider terms পরিবর্তিত হতে পারে।
- এটি prediction guarantee নয়; historical backtesting ছাড়া model output-কে নির্ভরযোগ্য ধরে নেবেন না।
