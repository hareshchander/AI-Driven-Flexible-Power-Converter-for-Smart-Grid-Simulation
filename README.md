# AI-Driven Flexible Power Converter for Smart Grid Simulation ⚡

![Smart Grid Simulation](https://img.shields.io/badge/Status-Operational-brightgreen)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.56-red)

## 🎯 Project Objective
Develop a simulation-based smart grid system where AI optimizes power flow between renewable sources, battery storage, and grid supply using a flexible power converter concept. The system demonstrates how intelligent control improves stability and efficiency in modern energy networks.

## 🚀 Features
- **Intelligent Energy Management**: Heuristic-based AI logic that prioritizes Renewable Energy (Solar/Wind) -> Battery -> Grid.
- **Dynamic Load Scenarios**: Simulation of Low, Medium, and High demand profiles with real-time fault/load-spike injection.
- **Interactive Dashboards**: Real-time power flow distribution and battery State of Charge (SoC) tracking via Plotly.
- **Stability Monitoring**: Automated status updates (Stable/Unstable/Critical) based on grid supply limits.
- **Performance Metrics**: Comparative analysis of "Baseline vs AI-Optimized" grid dependency and system efficiency.

## 📦 Technical Stack
- **Python**: Core simulation logic.
- **Streamlit**: Web interface and interactive components.
- **Pandas/NumPy**: Data processing and simulation engine.
- **Plotly**: Dynamic data visualization.

## 🛠️ Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/ai-smart-grid-simulation.git
   cd ai-smart-grid-simulation
   ```

2. **Create a virtual environment (optional but recommended)**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## 🧠 Concept Explanation
The "Flexible Power Converter" logic acts as a smart bridge:
1. **Surplus Mode**: When Renewable Generation > Load, excess energy is stored in the Battery.
2. **Deficit Mode**: When Load > Renewable Generation, the Battery discharges to support the grid.
3. **Grid Protection**: The AI controller calculates the minimum grid requirement to prevent overloading, ensuring system stability even during load spikes.

## 📊 Dashboard Overview
- **Power Flow Analysis**: 24-hour stacked bar chart of energy balance.
- **Efficiency & Stability**: Grid dependency comparison and battery SoC area charts.
- **AI Insights**: Stability index heatmap showing the system's resilience over time.

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
