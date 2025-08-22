from transformers import AutoTokenizer, AutoModelForCausalLM

model_name = "meta-llama/Llama-3.3-70B-Instruct"
save_path = "/ocean/projects/ses110006p/shared/models/llama-3.3-70B-Instruct"

# Download and cache locally
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name)

# Save to your desired path
tokenizer.save_pretrained(save_path)
model.save_pretrained(save_path)
