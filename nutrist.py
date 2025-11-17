# main.py - FastAPI Backend
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from PIL import Image
import google.generativeai as genai
import json
import io

# Load environment variables
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Initialize FastAPI app
app = FastAPI(title="The Nutritionist API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_gemini_response(input_prompt, image_parts):
    """Get response from Gemini AI"""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content([input_prompt, image_parts[0]])
        return response.text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gemini API error: {str(e)}")

def parse_nutrition_data(response_text):
    """Parse the JSON response from Gemini"""
    try:
        # Remove markdown code blocks if present
        response_text = response_text.replace('```json', '').replace('```', '').strip()
        
        start = response_text.find('{')
        end = response_text.rfind('}') + 1
        
        if start == -1 or end == 0:
            raise ValueError("No JSON object found in response")
        
        json_str = response_text[start:end]
        data = json.loads(json_str)
        
        # Validate required fields
        required_fields = ['food_items', 'total_calories', 'nutritional_breakdown', 'health_status']
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field: {field}")
        
        return data
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"JSON parsing error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing response: {str(e)}")

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the HTML frontend"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>The Nutritionist</title>
        <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0/dist/chartjs-plugin-datalabels.min.js"></script>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                overflow: hidden;
            }
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
            }
            .header p {
                font-size: 1.1em;
                opacity: 0.9;
            }
            .content {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 30px;
                padding: 30px;
            }
            .left-column, .right-column {
                padding: 20px;
            }
            .upload-section {
                border: 3px dashed #667eea;
                border-radius: 15px;
                padding: 40px;
                text-align: center;
                background: #f8f9ff;
                margin-bottom: 20px;
                cursor: pointer;
                transition: all 0.3s;
            }
            .upload-section:hover {
                background: #eef0ff;
                border-color: #764ba2;
            }
            .upload-section input {
                display: none;
            }
            .upload-icon {
                font-size: 4em;
                margin-bottom: 15px;
            }
            #preview {
                max-width: 100%;
                border-radius: 15px;
                margin-top: 20px;
                display: none;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }
            .analyze-btn {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                padding: 15px 40px;
                font-size: 1.1em;
                border-radius: 50px;
                cursor: pointer;
                width: 100%;
                margin-top: 20px;
                transition: transform 0.2s;
                font-weight: bold;
            }
            .analyze-btn:hover:not(:disabled) {
                transform: scale(1.05);
            }
            .analyze-btn:disabled {
                opacity: 0.5;
                cursor: not-allowed;
            }
            .results {
                display: none;
            }
            .food-item {
                background: #f8f9fa;
                padding: 15px;
                border-radius: 10px;
                margin: 10px 0;
                border-left: 4px solid #667eea;
            }
            .calories-box {
                background: #f0f2f6;
                padding: 30px;
                border-radius: 15px;
                text-align: center;
                margin: 20px 0;
            }
            .calories-box h3 {
                color: #666;
                margin-bottom: 10px;
            }
            .calories-box h1 {
                color: #FF6B6B;
                font-size: 3em;
            }
            .status-box {
                padding: 25px;
                border-radius: 15px;
                margin: 20px 0;
                border-left: 5px solid;
            }
            .status-healthy {
                background: #d4edda;
                border-color: #28a745;
                color: #155724;
            }
            .status-unhealthy {
                background: #f8d7da;
                border-color: #dc3545;
                color: #721c24;
            }
            .info-box {
                background: #d1ecf1;
                border-left: 4px solid #0c5460;
                padding: 15px;
                border-radius: 10px;
                margin: 15px 0;
                color: #0c5460;
            }
            .success-box {
                background: #d4edda;
                border-left: 4px solid #155724;
                padding: 15px;
                border-radius: 10px;
                margin: 15px 0;
                color: #155724;
            }
            .chart-container {
                position: relative;
                height: 500px;
                margin: 20px 0;
            }
            .details-table {
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                margin-top: 20px;
            }
            .detail-row {
                display: flex;
                justify-content: space-between;
                padding: 10px 0;
                border-bottom: 1px solid #dee2e6;
            }
            .detail-row:last-child {
                border-bottom: none;
            }
            .loading {
                text-align: center;
                padding: 40px;
                display: none;
            }
            .spinner {
                border: 4px solid #f3f3f3;
                border-top: 4px solid #667eea;
                border-radius: 50%;
                width: 50px;
                height: 50px;
                animation: spin 1s linear infinite;
                margin: 0 auto 20px;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            .section-title {
                color: #667eea;
                margin: 20px 0 15px;
                font-size: 1.5em;
                border-bottom: 2px solid #667eea;
                padding-bottom: 10px;
            }
            .error-box {
                background: #f8d7da;
                border-left: 4px solid #dc3545;
                padding: 20px;
                border-radius: 10px;
                margin: 20px 0;
                color: #721c24;
                display: none;
            }
            @media (max-width: 768px) {
                .content {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🥗 The Nutritionist</h1>
                <p>Upload a food image to get detailed nutritional analysis</p>
            </div>
            
            <div class="content">
                <div class="left-column">
                    <h2 class="section-title">📸 Image and Analysis</h2>
                    
                    <div class="upload-section" onclick="document.getElementById('fileInput').click()">
                        <div class="upload-icon">📤</div>
                        <h3>Choose an image</h3>
                        <p>Click to upload or drag and drop</p>
                        <p style="color: #999; margin-top: 10px;">JPG, JPEG, PNG</p>
                        <input type="file" id="fileInput" accept="image/jpeg,image/jpg,image/png">
                    </div>
                    
                    <img id="preview" alt="Preview">
                    
                    <button class="analyze-btn" id="analyzeBtn" disabled>🔍 Analyze Nutrition</button>
                    
                    <div class="loading" id="loading">
                        <div class="spinner"></div>
                        <p>Analyzing your food...</p>
                    </div>
                    
                    <div class="error-box" id="errorBox"></div>
                    
                    <div class="results" id="results">
                        <h2 class="section-title">📋 Food Items Details</h2>
                        <div id="foodItems"></div>
                        
                        <div class="calories-box">
                            <h3>Total Calories</h3>
                            <h1 id="totalCalories">0 kcal</h1>
                        </div>
                        
                        <div id="statusBox"></div>
                        
                        <h3 class="section-title">💡 Assessment</h3>
                        <div class="info-box" id="assessment"></div>
                        
                        <h3 class="section-title">📝 Recommendations</h3>
                        <div class="success-box" id="recommendations"></div>
                    </div>
                </div>
                
                <div class="right-column">
                    <div class="results" id="chartResults">
                        <h2 class="section-title">📊 Nutritional Breakdown</h2>
                        
                        <div class="chart-container">
                            <canvas id="nutritionChart"></canvas>
                        </div>
                        
                        <h3 class="section-title">📈 Detailed Values</h3>
                        <div class="details-table" id="detailsTable"></div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            let selectedFile = null;
            let chartInstance = null;

            document.getElementById('fileInput').addEventListener('change', function(e) {
                const file = e.target.files[0];
                if (file) {
                    // Validate file type
                    if (!file.type.match('image/(jpeg|jpg|png)')) {
                        alert('Please select a valid image file (JPG, JPEG, or PNG)');
                        return;
                    }
                    
                    selectedFile = file;
                    const reader = new FileReader();
                    reader.onload = function(event) {
                        const preview = document.getElementById('preview');
                        preview.src = event.target.result;
                        preview.style.display = 'block';
                        document.getElementById('analyzeBtn').disabled = false;
                        document.getElementById('errorBox').style.display = 'none';
                    };
                    reader.readAsDataURL(file);
                }
            });

            document.getElementById('analyzeBtn').addEventListener('click', async function() {
                if (!selectedFile) return;

                document.getElementById('loading').style.display = 'block';
                document.getElementById('results').style.display = 'none';
                document.getElementById('chartResults').style.display = 'none';
                document.getElementById('errorBox').style.display = 'none';

                const formData = new FormData();
                formData.append('file', selectedFile);

                try {
                    const response = await fetch('/analyze', {
                        method: 'POST',
                        body: formData
                    });

                    if (!response.ok) {
                        const error = await response.json();
                        throw new Error(error.detail || 'Analysis failed');
                    }

                    const data = await response.json();
                    displayResults(data);
                } catch (error) {
                    console.error('Error:', error);
                    document.getElementById('errorBox').textContent = 'Error: ' + error.message;
                    document.getElementById('errorBox').style.display = 'block';
                } finally {
                    document.getElementById('loading').style.display = 'none';
                }
            });

            function displayResults(data) {
                // Display food items
                const foodItemsDiv = document.getElementById('foodItems');
                foodItemsDiv.innerHTML = data.food_items.map(item => 
                    `<div class="food-item">🍽️ <strong>${item.name}</strong> — ${item.calories} calories</div>`
                ).join('');

                // Display total calories
                document.getElementById('totalCalories').textContent = `${data.total_calories} kcal`;

                // Display health status
                const statusBox = document.getElementById('statusBox');
                const isHealthy = data.health_status.toLowerCase() === 'healthy';
                statusBox.className = `status-box ${isHealthy ? 'status-healthy' : 'status-unhealthy'}`;
                statusBox.innerHTML = `<h2>${isHealthy ? '🟢' : '🔴'} Status: ${data.health_status.toUpperCase()}</h2>`;

                // Display assessment and recommendations
                document.getElementById('assessment').textContent = data.health_assessment;
                document.getElementById('recommendations').textContent = data.recommendations;

                // Create chart
                createChart(data.nutritional_breakdown);

                // Display detailed values
                displayDetailedValues(data.nutritional_breakdown);

                // Show results
                document.getElementById('results').style.display = 'block';
                document.getElementById('chartResults').style.display = 'block';
            }

            function createChart(nutrition) {
                const ctx = document.getElementById('nutritionChart').getContext('2d');
                
                if (chartInstance) {
                    chartInstance.destroy();
                }

                const chartData = [
                    nutrition.proteins,
                    nutrition.lipids,
                    nutrition.carbohydrates,
                    nutrition.vitamins,
                    nutrition.minerals,
                    nutrition.fibers,
                    nutrition.water
                ];

                chartInstance = new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: ['Proteins', 'Lipids', 'Carbohydrates', 'Vitamins', 'Minerals', 'Fibers', 'Water'],
                        datasets: [{
                            data: chartData,
                            backgroundColor: [
                                '#FF6B6B',
                                '#4ECDC4',
                                '#45B7D1',
                                '#FFA07A',
                                '#98D8C8',
                                '#F7DC6F',
                                '#85C1E2'
                            ],
                            borderWidth: 3,
                            borderColor: '#fff'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        layout: {
                            padding: 20
                        },
                        plugins: {
                            legend: {
                                display: true,
                                position: 'bottom',
                                labels: {
                                    padding: 15,
                                    font: {
                                        size: 12
                                    },
                                    generateLabels: function(chart) {
                                        const data = chart.data;
                                        return data.labels.map((label, i) => {
                                            const value = data.datasets[0].data[i];
                                            const total = data.datasets[0].data.reduce((a, b) => a + b, 0);
                                            const percentage = ((value / total) * 100).toFixed(1);
                                            return {
                                                text: `${label}: ${percentage}%`,
                                                fillStyle: data.datasets[0].backgroundColor[i],
                                                hidden: false,
                                                index: i
                                            };
                                        });
                                    }
                                }
                            },
                            title: {
                                display: true,
                                text: 'Nutritional Distribution Chart',
                                font: {
                                    size: 20,
                                    weight: 'bold'
                                },
                                padding: {
                                    bottom: 20
                                }
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        let label = context.label || '';
                                        if (label) {
                                            label += ': ';
                                        }
                                        label += context.parsed + ' ';
                                        const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                        const percentage = ((context.parsed / total) * 100).toFixed(1);
                                        label += '(' + percentage + '%)';
                                        return label;
                                    }
                                }
                            },
                            datalabels: {
                                color: '#000',
                                font: {
                                    weight: 'bold',
                                    size: 14
                                },
                                formatter: (value, context) => {
                                    const total = context.dataset.data.reduce((a, b) => a + b, 0);
                                    const percentage = ((value / total) * 100).toFixed(1);
                                    return percentage + '%';
                                },
                                backgroundColor: '#fff',
                                borderRadius: 4,
                                padding: 6
                            }
                        }
                    },
                    plugins: [ChartDataLabels]
                });
            }

            function displayDetailedValues(nutrition) {
                const details = [
                    { icon: '🥩', name: 'Proteins', value: nutrition.proteins, unit: 'g', color: '#FF6B6B' },
                    { icon: '🧈', name: 'Lipids (Fats)', value: nutrition.lipids, unit: 'g', color: '#4ECDC4' },
                    { icon: '🍞', name: 'Carbohydrates', value: nutrition.carbohydrates, unit: 'g', color: '#45B7D1' },
                    { icon: '💊', name: 'Vitamins', value: nutrition.vitamins, unit: '% DV', color: '#FFA07A' },
                    { icon: '⚡', name: 'Minerals', value: nutrition.minerals, unit: '% DV', color: '#98D8C8' },
                    { icon: '🌾', name: 'Fibers', value: nutrition.fibers, unit: 'g', color: '#F7DC6F' },
                    { icon: '💧', name: 'Water', value: nutrition.water, unit: 'ml', color: '#85C1E2' }
                ];

                const detailsHTML = details.map(item => `
                    <div class="detail-row">
                        <span><strong>${item.icon} ${item.name}</strong></span>
                        <span style="color: ${item.color}; font-weight: bold;">${item.value} ${item.unit}</span>
                    </div>
                `).join('');

                document.getElementById('detailsTable').innerHTML = detailsHTML + 
                    '<p style="text-align: center; color: #6c757d; margin-top: 15px;"><i>DV = Daily Value</i></p>';
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.post("/analyze")
async def analyze_food(file: UploadFile = File(...)):
    """Analyze food image and return nutritional information"""
    try:
        # Validate file type
        if file.content_type not in ["image/jpeg", "image/jpg", "image/png"]:
            raise HTTPException(status_code=400, detail="Invalid file type. Please upload JPG, JPEG, or PNG")
        
        # Read image
        contents = await file.read()
        
        # Validate image can be opened
        try:
            image = Image.open(io.BytesIO(contents))
            image.verify()
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid or corrupted image file")
        
        # Prepare image data for Gemini
        image_parts = [{
            "mime_type": file.content_type,
            "data": contents
        }]
        
        # Prompt for Gemini
        input_prompt = """
You are an expert nutritionist. Analyze the food items in the image and provide a detailed nutritional breakdown.

Return your response ONLY as a valid JSON object with this exact structure (no markdown, no backticks, just pure JSON):

{
    "food_items": [
        {"name": "Item name", "calories": number}
    ],
    "total_calories": number,
    "nutritional_breakdown": {
        "proteins": number (in grams),
        "lipids": number (in grams),
        "carbohydrates": number (in grams),
        "vitamins": number (estimated percentage of daily value),
        "minerals": number (estimated percentage of daily value),
        "fibers": number (in grams),
        "water": number (in ml or grams)
    },
    "health_status": "healthy" or "unhealthy",
    "health_assessment": "Brief explanation of why it's healthy or unhealthy",
    "recommendations": "Suggestions for improving the diet"
}

Make sure all numbers are realistic estimates based on standard portion sizes.
"""
        
        # Get response from Gemini
        response = get_gemini_response(input_prompt, image_parts)
        
        # Parse and return nutrition data
        nutrition_data = parse_nutrition_data(response)
        
        return JSONResponse(content=nutrition_data)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "The Nutritionist API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)