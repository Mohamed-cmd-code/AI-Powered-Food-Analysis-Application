
# 🥗 The Nutritionist - AI-Powered Food Analysis Application

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.5-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

An intelligent web application that analyzes food images using Google's Gemini AI to provide comprehensive nutritional information, health assessments, and dietary recommendations.

## 🌟 Features

- **📸 Image Upload & Analysis**: Upload food images and get instant AI-powered nutritional analysis
- **📊 Interactive Pie Chart**: Visual representation of nutritional breakdown with percentages
- **🔴🟢 Health Status Indicator**: Automatic classification of food as healthy or unhealthy with color-coded status
- **📋 Detailed Nutritional Breakdown**: 
  - Proteins (grams)
  - Lipids/Fats (grams)
  - Carbohydrates (grams)
  - Vitamins (% Daily Value)
  - Minerals (% Daily Value)
  - Fibers (grams)
  - Water content (ml)
- **🍽️ Food Item Recognition**: Identifies individual food items with calorie counts
- **💡 Health Assessment**: AI-generated explanation of nutritional value
- **📝 Dietary Recommendations**: Personalized suggestions for diet improvement
- **🎨 Modern UI/UX**: Beautiful gradient design with responsive layout

## 🚀 Technologies Used

### Backend
- **FastAPI** (v0.115.5) - High-performance Python web framework
- **Python** (3.8+) - Core programming language
- **Google Generative AI** (Gemini API) - AI-powered image analysis
- **Pillow** (v11.0.0) - Image processing
- **python-dotenv** (v1.0.1) - Environment variable management
- **Uvicorn** (v0.32.1) - ASGI server

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling with modern gradients
- **JavaScript (ES6+)** - Interactive functionality
- **Chart.js** (v4.4.0) - Data visualization
- **ChartJS DataLabels Plugin** - Enhanced chart labels

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- Google Gemini API Key (free tier available)

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/nutritionist-ai.git
cd nutritionist-ai
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Set Up Environment Variables
Create a `.env` file in the root directory:
```bash
GOOGLE_API_KEY=your_gemini_api_key_here
```

To get your API key:
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a new project or select existing one
3. Generate an API key
4. Copy and paste into your `.env` file

### Step 4: Run the Application
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Step 5: Access the Application
Open your browser and navigate to:
```
http://localhost:8000
```

## 📁 Project Structure

```
nutritionist-ai/
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── .env                   # Environment variables (create this)
├── .gitignore            # Git ignore file
└── README.md             # Project documentation
```

## 🎯 How to Use

1. **Upload Image**: Click the upload area or drag and drop a food image
2. **Supported Formats**: JPG, JPEG, PNG
3. **Click Analyze**: Press the "Analyze Nutrition" button
4. **View Results**: 
   - Left panel: Food items, calories, health status, and recommendations
   - Right panel: Interactive nutritional pie chart and detailed values

## 🔑 API Endpoints

### `GET /`
Returns the main HTML interface

### `POST /analyze`
Analyzes uploaded food image
- **Input**: Multipart form data with image file
- **Output**: JSON with nutritional data

### `GET /health`
Health check endpoint
- **Output**: API status

## 📊 Example Response

```json
{
  "food_items": [
    {"name": "Grilled Chicken", "calories": 165},
    {"name": "Brown Rice", "calories": 216}
  ],
  "total_calories": 381,
  "nutritional_breakdown": {
    "proteins": 35,
    "lipids": 8,
    "carbohydrates": 45,
    "vitamins": 25,
    "minerals": 20,
    "fibers": 3,
    "water": 150
  },
  "health_status": "healthy",
  "health_assessment": "Balanced meal with good protein content",
  "recommendations": "Add more vegetables for increased fiber"
}
```

## 🎨 Screenshots

### Main Interface
- Clean, modern design with gradient background
- Two-column layout for optimal information display

### Nutritional Chart
- Interactive doughnut chart with percentage labels
- Color-coded segments for each nutrient
- Hover tooltips for detailed information

### Health Status
- Green indicator for healthy foods
- Red indicator for unhealthy foods
- Detailed assessment and recommendations

## ⚡ Benefits

1. **Instant Analysis**: Get nutritional information in seconds
2. **Visual Learning**: Understand nutrition through interactive charts
3. **Health Awareness**: Learn whether your food choices are healthy
4. **Dietary Guidance**: Receive AI-powered recommendations
5. **User-Friendly**: No technical knowledge required
6. **Free to Use**: Leverages free tier of Gemini API
7. **Privacy-Focused**: No data storage, instant analysis only

## 🔧 Troubleshooting

### API Quota Exceeded
If you see "429 Quota exceeded" error:
- Wait a few minutes before retrying
- The app automatically tries multiple Gemini models
- Consider upgrading to paid tier for higher limits
- Check usage at: https://ai.dev/usage

### Image Not Analyzing
- Ensure image is JPG, JPEG, or PNG format
- Check file size (recommended < 10MB)
- Verify your API key is correct in `.env`

### Server Won't Start
- Ensure port 8000 is not in use
- Check all dependencies are installed
- Verify Python version is 3.8+

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**Your Name**
- LinkedIn: [Your LinkedIn Profile](https://www.linkedin.com/in/mohamedaloui/)
- GitHub: [Your GitHub Profile](https://github.com/Mohamed-cmd-code?tab=repositories)
- Email: your.email@example.com

## 🙏 Acknowledgments

- Google Gemini AI for powerful image analysis
- FastAPI team for excellent framework
- Chart.js community for visualization tools
- All contributors and testers

## 📈 Future Enhancements

- [ ] Meal planning feature
- [ ] Food database integration
- [ ] Multi-language support
- [ ] Mobile app version
- [ ] User accounts and history tracking
- [ ] Barcode scanning
- [ ] Recipe suggestions based on available ingredients
- [ ] Export reports as PDF

## 🐛 Known Issues

- Chart labels may overlap on very small screen sizes
- API rate limits on free tier (15 requests/minute)

## 💬 Support

For support, email your.email@example.com or open an issue on GitHub.

---

⭐ If you find this project useful, please consider giving it a star on GitHub!

**Made with ❤️ and AI**