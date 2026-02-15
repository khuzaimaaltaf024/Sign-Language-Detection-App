from pyngrok import ngrok
import os

# 1. Open a ngrok tunnel to the Streamlit default port 8501
public_url = ngrok.connect(port=8501)
print("Streamlit app will be available at:", public_url)

# 2. Run Streamlit app
os.system("streamlit run app.py")
