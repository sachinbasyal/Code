# Required Libraries
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from selenium import webdriver
from axe_selenium_python import Axe
import json
import warnings

# Suppress warnings to reduce console clutter
warnings.filterwarnings("ignore")

# Load tokenizer and model
try:
    MODEL_PATH = "./models/llama/llama-2-7b-chat-hf"  # Folder containing model files
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        device_map="cpu",
        torch_dtype=torch.float32,  # Required for CPU
        low_cpu_mem_usage=True      # Reduces memory spikes
    )
    USE_AI = True  # Flag indicating local AI is available
    print("✅ Local AI model loaded successfully")
except Exception as e:
    print(f"❌ Failed to load local AI model: {str(e)}")
    USE_AI = False
    model = None
    tokenizer = None

# Step 1: Optimized suggestion generator for CPU
def get_ai_suggestion(issue):
    if not USE_AI:
        return "(AI unavailable)"
    
    try:
        # Lightweight prompt with truncated HTML
        html_snippets = [node['html'][:150] + "..." if len(node['html']) > 150 else node['html'] 
                        for node in issue['nodes']]
        
        prompt = f"""Fix this accessibility issue:
        - Problem: {issue['help']}
        - Elements: {html_snippets}
        Solution:"""
        
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        outputs = model.generate(
            inputs.input_ids,
            max_new_tokens=100,  # Short responses for CPU
            do_sample=True,
            temperature=0.7,
            top_p=0.9
        )
        return tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    except Exception as e:
        return f"(AI Error: {str(e)[:100]})"

# Step 2: Setup WebDriver
driver = webdriver.Chrome()
driver.get("https://sachinbasyal.com")

# Step 3: Run axe-core Audit
axe = Axe(driver)
axe.inject()
results = axe.run()
violations = results["violations"]
    
# Step 4: Generate Report
# Generate report (with CPU-friendly settings)
report = []
for idx, issue in enumerate(violations[:5]):  # Process only first 5 issues for demo
    entry = {
        "Issue": issue['help'],
        "Description": issue['description'],
        "Impact": issue['impact'],
        "Elements": [node['html'][:200] for node in issue['nodes']],  # Truncated HTML
    }
    
    if USE_AI:
        entry["AI_Suggestion"] = get_ai_suggestion(issue)  # Shorter key name
    else:
        entry["AI_Suggestion"] = "Enable AI for suggestions"
    
    report.append(entry)
    print(f"Processed issue {idx+1}/{min(5, len(violations))}")

driver.quit()

# Save optimized JSON
with open("accessibility_report.json", "w", encoding='utf-8') as f:
    json.dump(report, f, indent=2, ensure_ascii=False)

print("Report generated with CPU-friendly AI suggestions!")
