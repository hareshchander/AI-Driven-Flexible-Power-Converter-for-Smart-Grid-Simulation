import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AI-Driven Smart Grid Simulation",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- THEME STYLING ---
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# --- SIMULATION ENGINE ---
class SmartGridSimulator:
    def __init__(self, demand_profile, solar_max, wind_max, grid_stability, battery_capacity, initial_charge):
        self.demand_profile = demand_profile
        self.solar_max = solar_max
        self.wind_max = wind_max
        self.grid_stability = grid_stability
        self.battery_capacity = battery_capacity
        self.battery_soc = initial_charge / 100.0
        self.time_steps = 24
        
    def generate_profiles(self):
        # Time array
        times = [datetime(2026, 4, 20) + timedelta(hours=i) for i in range(self.time_steps)]
        
        # Load profile generation
        if self.demand_profile == "Low":
            base_load = np.array([10, 8, 7, 7, 8, 12, 18, 25, 30, 28, 25, 22, 22, 25, 28, 30, 35, 45, 50, 48, 40, 30, 20, 15])
        elif self.demand_profile == "Medium":
            base_load = np.array([20, 15, 12, 12, 15, 25, 40, 55, 60, 55, 50, 45, 45, 50, 55, 60, 70, 85, 95, 90, 75, 55, 40, 30])
        elif self.demand_profile == "High":
            base_load = np.array([40, 35, 30, 30, 35, 50, 70, 90, 100, 95, 90, 85, 85, 90, 95, 100, 110, 130, 150, 140, 120, 100, 80, 60])
        else: # Custom
            base_load = np.full(self.time_steps, 50)
            
        # Solar profile (Bell curve)
        solar_gen = self.solar_max * np.maximum(0, np.sin(np.pi * (np.arange(self.time_steps) - 6) / 12))
        
        # Wind profile (Variable)
        np.random.seed(42)
        wind_gen = self.wind_max * (0.5 + 0.5 * np.random.rand(self.time_steps))
        
        return times, base_load, solar_gen, wind_gen

    def run_simulation(self, use_ai=True):
        times, load, solar, wind = self.generate_profiles()
        
        solar_used = []
        wind_used = []
        battery_action = [] # Positive = discharge, Negative = charge
        grid_usage = []
        soc_history = []
        stability = []
        current_soc = self.battery_soc
        
        renewable_total = solar + wind
        
        for i in range(self.time_steps):
            demand = load[i]
            gen = renewable_total[i]
            
            if use_ai:
                # AI Logic: Prioritize Renewables -> Battery -> Grid
                if gen >= demand:
                    # Excess energy
                    used_ren = demand
                    excess = gen - demand
                    # Charge battery if not full
                    charge_amount = min(excess, (1.0 - current_soc) * self.battery_capacity)
                    current_soc += charge_amount / self.battery_capacity
                    battery_action.append(-charge_amount)
                    grid_usage.append(0)
                else:
                    # Deficit
                    used_ren = gen
                    deficit = demand - gen
                    # Use battery
                    discharge_amount = min(deficit, current_soc * self.battery_capacity)
                    current_soc -= discharge_amount / self.battery_capacity
                    battery_action.append(discharge_amount)
                    # Remaining deficit from grid
                    grid_usage.append(deficit - discharge_amount)
            else:
                # Basic Logic: Renewables -> Grid (No Battery optimization)
                used_ren = min(demand, gen)
                battery_action.append(0)
                grid_usage.append(max(0, demand - gen))
            
            soc_history.append(current_soc * 100)
            
            # Stability Check
            if grid_usage[-1] > (self.grid_stability * 1.5):
                stability.append("Critical/Overloaded")
            elif grid_usage[-1] > self.grid_stability:
                stability.append("Unstable")
            else:
                stability.append("Stable")
        
        df = pd.DataFrame({
            'Time': times,
            'Demand': load,
            'Solar': solar,
            'Wind': wind,
            'Renewable_Used': renewable_total,
            'Battery_Action': battery_action,
            'Grid_Usage': grid_usage,
            'SOC': soc_history,
            'Stability': stability
        })
        return df

# --- UI COMPONENTS ---
def main():
    st.title("⚡ AI-Driven Flexible Power Converter for Smart Grid")
    st.markdown("### Intelligent Energy Management System Simulation")
    
    # --- SIDEBAR INPUTS ---
    st.sidebar.header("🕹️ Simulation Controls")
    
    demand_type = st.sidebar.selectbox("Demand Profile", ["Low", "Medium", "High"])
    solar_input = st.sidebar.slider("Solar Generation Capacity (kW)", 0, 100, 50)
    wind_input = st.sidebar.slider("Wind Generation Capacity (kW)", 0, 100, 30)
    
    st.sidebar.markdown("---")
    st.sidebar.header("🔋 Energy Storage System")
    battery_cap = st.sidebar.number_input("Battery Capacity (kWh)", 10, 500, 100)
    initial_soc = st.sidebar.slider("Initial Battery Charge (%)", 0, 100, 50)
    
    st.sidebar.markdown("---")
    st.sidebar.header("🌐 Grid Parameters")
    grid_cap = st.sidebar.slider("Grid Supply Limit (kW)", 10, 200, 80)
    
    st.sidebar.markdown("---")
    trigger_fault = st.sidebar.checkbox("Simulate Load Spike (18:00)")

    # --- SIMULATION EXECUTION ---
    sim = SmartGridSimulator(demand_type, solar_input, wind_input, grid_cap, battery_cap, initial_soc)
    
    # Baseline vs AI
    df_no_ai = sim.run_simulation(use_ai=False)
    df_ai = sim.run_simulation(use_ai=True)
    
    # Inject fault if triggered
    if trigger_fault:
        df_ai.loc[18, 'Demand'] += 50
        df_no_ai.loc[18, 'Demand'] += 50
        # Re-run AI logic for the spike hour
        deficit = df_ai.loc[18, 'Demand'] - (df_ai.loc[18, 'Solar'] + df_ai.loc[18, 'Wind'])
        # Simplified re-calc for demonstration
        if deficit > 0:
            bat_avail = (df_ai.loc[17, 'SOC'] / 100) * battery_cap
            df_ai.loc[18, 'Battery_Action'] = min(deficit, bat_avail)
            df_ai.loc[18, 'Grid_Usage'] = deficit - df_ai.loc[18, 'Battery_Action']
            df_ai.loc[18, 'SOC'] = df_ai.loc[17, 'SOC'] - (df_ai.loc[18, 'Battery_Action'] / battery_cap * 100)
        
        # Stability check update for spike
        for df in [df_ai, df_no_ai]:
            if df.loc[18, 'Grid_Usage'] > (grid_cap * 1.5): df.loc[18, 'Stability'] = "Critical/Overloaded"
            elif df.loc[18, 'Grid_Usage'] > grid_cap: df.loc[18, 'Stability'] = "Unstable"
            else: df.loc[18, 'Stability'] = "Stable"

    # --- DASHBOARD METRICS ---
    col1, col2, col3, col4 = st.columns(4)
    
    total_demand = df_ai['Demand'].sum()
    total_grid = df_ai['Grid_Usage'].sum()
    efficiency = ((total_demand - total_grid) / total_demand) * 100
    grid_reduction = ((df_no_ai['Grid_Usage'].sum() - total_grid) / df_no_ai['Grid_Usage'].sum()) * 100 if df_no_ai['Grid_Usage'].sum() > 0 else 0
    
    with col1:
        st.metric("System Efficiency", f"{efficiency:.1f}%", f"{efficiency - 65:.1f}% vs baseline")
    with col2:
        st.metric("Grid Dependency Reduction", f"{grid_reduction:.1f}%", delta_color="normal")
    with col3:
        status = df_ai['Stability'].iloc[-1]
        color = "green" if status == "Stable" else "orange" if status == "Unstable" else "red"
        st.markdown(f"**Current Status:** <span style='color:{color}'>{status}</span>", unsafe_allow_html=True)
        st.progress(100 if status == "Stable" else 50 if status == "Unstable" else 20)
    with col4:
        st.metric("Avg. Load", f"{df_ai['Demand'].mean():.1f} kW")

    # --- VISUALIZATIONS ---
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["📊 Power Flow Analysis", "📈 Efficiency & Stability", "🧠 AI Insights"])
    
    with tab1:
        st.subheader("Time-Series Power Distribution")
        fig_flow = go.Figure()
        fig_flow.add_trace(go.Scatter(x=df_ai['Time'], y=df_ai['Demand'], name='Load Demand', line=dict(color='black', width=3, dash='dash')))
        fig_flow.add_trace(go.Bar(x=df_ai['Time'], y=df_ai['Solar'], name='Solar Gen', marker_color='#FFD700'))
        fig_flow.add_trace(go.Bar(x=df_ai['Time'], y=df_ai['Wind'], name='Wind Gen', marker_color='#87CEEB'))
        fig_flow.add_trace(go.Bar(x=df_ai['Time'], y=df_ai['Battery_Action'], name='Battery (Discharge+ / Charge-)', marker_color='#32CD32'))
        fig_flow.add_trace(go.Scatter(x=df_ai['Time'], y=df_ai['Grid_Usage'], name='Grid Supply', line=dict(color='red', width=2)))
        
        fig_flow.update_layout(barmode='relative', title="24-Hour Energy Balance", xaxis_title="Time of Day", yaxis_title="Power (kW)", height=500)
        st.plotly_chart(fig_flow, use_container_width=True)

    with tab2:
        col_a, col_b = st.columns(2)
        
        with col_a:
            st.subheader("Grid Dependency: Before vs After AI")
            comp_df = pd.DataFrame({
                'Mode': ['Baseline (No AI)', 'AI-Optimized'],
                'Grid Energy Used (kWh)': [df_no_ai['Grid_Usage'].sum(), df_ai['Grid_Usage'].sum()]
            })
            fig_comp = px.bar(comp_df, x='Mode', y='Grid Energy Used (kWh)', color='Mode', color_discrete_sequence=['#ff4b4b', '#1f77b4'])
            st.plotly_chart(fig_comp, use_container_width=True)
            
        with col_b:
            st.subheader("Battery State of Charge (SoC)")
            fig_soc = px.area(df_ai, x='Time', y='SOC', title="Battery Charge Level (%)", color_discrete_sequence=['#2ecc71'])
            fig_soc.update_yaxes(range=[0, 100])
            st.plotly_chart(fig_soc, use_container_width=True)

    with tab3:
        st.subheader("System Stability Heatmap")
        stability_map = {"Stable": 1, "Unstable": 2, "Critical/Overloaded": 3}
        df_ai['Stability_Val'] = df_ai['Stability'].map(stability_map)
        
        fig_stab = px.line(df_ai, x='Time', y='Stability_Val', title="Stability Index Over Time")
        fig_stab.update_layout(yaxis=dict(tickvals=[1, 2, 3], ticktext=['Stable', 'Unstable', 'Critical']))
        st.plotly_chart(fig_stab, use_container_width=True)
        
        with st.expander("ℹ️ How the AI Control Logic Works"):
            st.write("""
            1. **Primary Source**: The system always prioritizes **Renewable Energy** (Solar + Wind).
            2. **Storage Management**: If there is excess renewable energy, the AI directs the **Flexible Power Converter** to charge the battery.
            3. **Peak Shaving**: When demand exceeds generation, the AI discharges the battery instead of drawing from the grid.
            4. **Grid as Last Resort**: The Grid is only used when battery is depleted and renewables are insufficient, maintaining a 'Stable' status as long as demand is below the Grid Limit.
            """)

    # --- DATA SUMMARY ---
    if st.checkbox("Show Raw Simulation Data"):
        st.dataframe(df_ai)

if __name__ == "__main__":
    main()
