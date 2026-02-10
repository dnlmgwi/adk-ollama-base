# AI Analysis Troubleshooting Guide

## Problem
You're getting fallback responses instead of actual AI analysis:
```
"Analysis of your choice: "Invest in a small, 5kVA diesel generator..." - This decision demonstrates business thinking and consideration of key factors."
```

## Root Cause Analysis

The AI analysis pipeline has been simplified to two layers:

### 1. **Direct Ollama Call** (Primary Path)
- **Dependencies**: Ollama Service only
- **Flow**: Request → Direct Ollama Call → Return Analysis
- **Failure Points**: Ollama API issues, authentication, network connectivity

### 2. **Generic Fallback** (Last Resort)
- **Dependencies**: None
- **Flow**: Generate static response based on choice text
- **This is what you're currently seeing**

## Removed Components
- ❌ **Redis Queue System** - Removed to eliminate Redis dependency
- ❌ **Response Caching** - Removed to simplify the system
- ❌ **Rate Limiting** - Removed to reduce complexity

## Diagnostic Tools Added

### 1. **Enhanced Logging**
- Added detailed error logging in `AIAnalysisQueueService.ts`
- Added environment validation in `ollamaService.ts`
- Added pipeline logging in `simulationEngine.ts`

### 2. **Test AI Analysis Button**
- Added "Test AI Analysis" button to chat interface
- Tests all three layers of the AI analysis pipeline
- Shows which components are working/failing

### 3. **Diagnostic API Endpoint**
```
GET /api/v1/testing/ai-analysis/test/{scenarioId}?choice=your_test_choice
```

## Environment Variables Required

Check these environment variables are properly set:

```bash
OLLAMA_API_KEY=your_api_key_here
OLLAMA_MODEL=gpt-oss:120b  # or your preferred model
OLLAMA_BASE_URL=https://ollama.com  # or your Ollama instance URL
```

## Common Issues & Solutions

### Issue 1: Ollama API Issues
**Symptoms**: Both queue and direct calls fail
**Solutions**:
- Verify API key is valid
- Check if Ollama service is running
- Test API endpoint manually
- Verify model name exists

### Issue 3: Network/Timeout Issues
**Symptoms**: Requests timeout, fall back to generic response
**Solutions**:
- Increase timeout values
- Check network connectivity
- Use local Ollama instance if possible

## Testing Steps

1. **Click "Test AI Analysis" button** in the chat interface
2. **Check the results**:
   - ✅ Redis Available: Redis is working
   - ✅ Ollama Direct Call: Ollama API is working
   - ✅ Queue System: Full pipeline is working
   - ❌ Any failures: Check the error messages

3. **Check server logs** for detailed error information

## Quick Fixes

### Bypass Queue System (Temporary)
If Redis is the issue, the code now automatically falls back to direct Ollama calls.

### Use Local Ollama
Set up local Ollama instance:
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull a model
ollama pull llama2

# Set environment variables
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2
```

### Mock AI Analysis (Development)
For development, you can temporarily modify the simulation engine to always use the fallback analysis with better content.

## Next Steps

1. Run the diagnostic test to identify which component is failing
2. Check server logs for specific error messages
3. Verify environment variables are set correctly
4. Test individual components (Redis, Ollama) separately