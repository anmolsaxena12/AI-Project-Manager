# Migration Guide: OpenAI to Gemini

This project has been migrated from OpenAI to Google Gemini API.

## Changes Made

### Configuration
- **Old**: `OPENAI_API_KEY` environment variable
- **New**: `GEMINI_API_KEY` environment variable

### Dependencies
- **Removed**: `langchain-openai`
- **Added**: `langchain-google-genai` and `google-generativeai`

### Model
- **Old**: `gpt-4` (default)
- **New**: `gemini-pro` (default)

## Migration Steps

1. **Update your `.env` file:**
   ```bash
   # Remove this line:
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Add this line:
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

2. **Get your Gemini API key:**
   - Visit https://makersuite.google.com/app/apikey
   - Sign in with your Google account
   - Create a new API key
   - Copy the key to your `.env` file

3. **Reinstall dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Update any custom code:**
   - If you have custom agents, update model references from `gpt-4` to `gemini-pro`
   - The API interface remains the same through LangChain

## Benefits of Gemini

- **Cost-effective**: Generally lower pricing than GPT-4
- **High performance**: Excellent for analysis and reasoning tasks
- **Multimodal**: Supports text, images, and more (future expansion)
- **Fast responses**: Optimized for speed

## Model Options

Available Gemini models you can use:
- `gemini-pro`: General purpose model (default)
- `gemini-pro-vision`: For multimodal tasks
- `gemini-1.5-pro`: Latest advanced model (if available)

To use a different model, pass it when initializing agents:
```python
agent = VelocityAnalysisAgent()  # Uses gemini-pro by default
# Or specify a different model in base_agent.py
```

