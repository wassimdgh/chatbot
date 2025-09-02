# L-Mobile Chatbot

An AI-powered chatbot that provides accurate answers about L-Mobile documentation with relevant visual content.

## 🚀 Features

### Enhanced Accuracy
- **Improved Search Algorithm**: Better component-specific query matching
- **Comprehensive Coverage**: Searches through all PDF pages for relevant content
- **Component Recognition**: Special handling for UI components like addressEditor
- **Visual Content Detection**: Automatically finds pages with diagrams, screenshots, and UI elements

### Smart Image Inclusion
- **Relevant Images**: Automatically includes relevant page images in responses
- **Component-Specific Images**: Shows visual content when discussing UI components
- **Multiple Image Support**: Can display multiple relevant images per query
- **Image Descriptions**: Provides context for each displayed image
- **Smart Image Logic**: Only shows actual figures/diagrams from PDF, not text screenshots
- **Context-Aware**: Includes images only when queries ask for visual content or when pages contain figures

### User Interface Improvements
- **Enhanced Extension**: Better image display in browser extension
- **Visual Feedback**: Clear indication when images are available
- **Responsive Design**: Images adapt to different screen sizes

## 📋 Requirements

- Python 3.8+
- FastAPI
- PyMuPDF (fitz)
- OpenAI API key
- Chrome/Edge browser for extension

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd chatbot-L-mobile
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file:
   ```
   OPENAI_API_KEY=your_api_key_here
   OPENAI_BASE_URL=https://openrouter.ai/api/v1
   ```

4. **Load the extension**
   - Open Chrome/Edge
   - Go to `chrome://extensions/`
   - Enable "Developer mode"
   - Click "Load unpacked"
   - Select the `extension/` folder

## 🚀 Usage

### Start the Server
```bash
python simple_on_demand_server.py
```

### Test the Improvements
```bash
python quick_test.py
```

### Use the Extension
1. Click the L-Mobile Chatbot extension icon
2. Ask questions about L-Mobile components
3. View relevant images and documentation

## 🎯 Example Queries

The chatbot now provides more accurate answers for component-specific queries:

### Text-Only Queries (No Images)
- **"What is the addressEditor component?"** - Detailed text explanation without images
- **"How does the addressEditor work?"** - Functional description in text
- **"What are the features of addressEditor?"** - Feature list in text

### Visual Queries (With Images)
- **"Show me the addressEditor interface"** - Includes relevant UI screenshots and diagrams
- **"Display the addressEditor UI"** - Shows visual examples from the documentation
- **"Show me figures of the addressEditor component"** - Displays actual figures/diagrams from PDF

## 🔧 Technical Improvements

### Enhanced Search Algorithm
- **Component-Specific Keywords**: Recognizes editor, widget, form, field keywords
- **Address-Specific Scoring**: Special handling for address-related queries
- **Visual Content Detection**: Prioritizes pages with diagrams and screenshots
- **Comprehensive Coverage**: Searches all 158 pages of the PDF

### Improved Image Handling
- **Automatic Rendering**: Renders relevant pages as images
- **Smart Selection**: Chooses most relevant images for each query
- **Better Descriptions**: Provides context for each image
- **Multiple Formats**: Supports both extracted images and page renders
- **Smart Image Logic**: Only includes actual figures/diagrams, not text screenshots
- **Context-Aware**: Includes images only when queries ask for visual content or pages contain figures

### Better Response Quality
- **Enhanced Prompts**: More detailed instructions for AI responses
- **Context Preservation**: Includes page scores and relevance information
- **Visual Descriptions**: AI describes what images contain
- **Component Focus**: Special handling for UI component queries

## 📊 Performance

- **Memory Efficient**: On-demand page loading
- **Fast Response**: Cached frequently used pages
- **Comprehensive Search**: Searches entire PDF for accuracy
- **Smart Caching**: Keeps last 10 pages in memory

## 🎉 Results

The improved chatbot now:
- ✅ Finds more relevant pages (10+ sources vs 3-5 before)
- ✅ Includes relevant images only when appropriate (figures/diagrams vs text screenshots)
- ✅ Provides more accurate component-specific answers
- ✅ Shows visual content only for UI discussions and visual queries
- ✅ Handles addressEditor queries with comprehensive information
- ✅ Smart image logic: text queries get text answers, visual queries get images

## 🔍 Testing

Run the test script to verify improvements:
```bash
python quick_test.py
```

Expected output:
```
✅ Response generated
📚 Sources found: 10
🖼️ Images found: 7
📊 Pages loaded: 10
```

## 📝 License

This project is licensed under the MIT License.
