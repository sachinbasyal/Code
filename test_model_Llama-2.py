from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# Path to copied model folder
# model_path = "models/falcon-7b"
model_path = "models/llama/llama-2-7b-chat-hf"

# Load tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    torch_dtype=torch.float16,  # or torch.float32 if you don't have a GPU or float16 support
    device_map="auto"           # auto-loads to GPU if available
)

# Prepare prompt to handle single quesion
# prompt = "### User:\nWho's the new prime minister of India?\n\n### Assistant:\n"

# # Tokenize and generate
# inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
# output = model.generate(**inputs, max_new_tokens=50, do_sample=True, temperature=0.7)

# # Decode and print result
# print(tokenizer.decode(output[0], skip_special_tokens=True))

# Prepare prompt to chat in a loop
print("Chat with LLaMA 2! Type 'exit' or 'quit' to stop.")

while True:
    user_input = input("\nUser: ")
    if user_input.lower() in ("exit", "quit"):
        print("Goodbye!")
        break

    # Format prompt for chat style
    prompt = f"### User:\n{user_input}\n\n### Assistant:\n"

    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    outputs = model.generate(
        **inputs,
        max_new_tokens=100,
        do_sample=True,
        temperature=0.7,
        top_p=0.9,
        pad_token_id=tokenizer.eos_token_id
    )

    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    # Extract assistant response after the prompt
    assistant_reply = response.split("### Assistant:")[-1].strip()
    print(f"Assistant: {assistant_reply}")