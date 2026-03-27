with open('README.md', 'r') as f:  
    content = f.read()  
  
content = content.replace('ÃÄÄ tests/', 'ÃÄÄ ui/                          # Streamlit web interface\n³   ÀÄÄ streamlit_app.py         # Interactive loan assessment UI\nÃÄÄ tests/')  
  
old = '## ?? Testing Individual Agents'  
new = '''## ??? Streamlit Web UI  
  
A Streamlit-based web interface is available for interactive loan assessments.  
  
### Run the Streamlit UI  
  
```bash  
streamlit run ui/streamlit_app.py  
```  
  
The UI will open at `http://localhost:8501` and provides:  
  
- **Sidebar Input Form**: Enter borrower details and financial data  
- **Financial Snapshot**: Real-time display of input metrics  
- **AI Decision Output**: Shows decision, risk score, policy analysis, and explanation  
- **Backend Integration**: Connects to the FastAPI backend at `http://127.0.0.1:8000`  
  
 Ensure the FastAPI backend is running before using the Streamlit UI.  
  
---  
  
## ?? Testing Individual Agents'''  
  
content = content.replace(old, new)  
  
with open('README.md', 'w') as f:  
    f.write(content)  
  
print('Done') 
