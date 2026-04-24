# Setup environment
conda create --name main-ds python=3.9
conda activate main-ds
pip install numpy pandas scipy matplotlib seaborn jupyter streamlit babel
pip install folium streamlit-folium

# Buat requirements.txt
pip freeze > requirements.txt (ke ekstrak semua lib)

# Run streamlit app
cd "F:\DWI AURA\Dicoding\submission_DwiAuraNingrum\dashboard"
streamlit run dashboard.py

Local URL: http://localhost:8501
Network URL: http://192.168.1.6:8501