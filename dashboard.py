"""
G-Tracker Interactive Dashboard - Streamlit Application
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import datetime
from typing import Dict, List
import logging

from config import config
from data_loader import GTrackerDataLoader, get_contractor_performance, get_activity_analysis
from analysis_engine import GTrackerAnalysisEngine
from ml_models import MLModelManager

# Page configuration
st.set_page_config(
    page_title="G-Tracker Autonomous Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

class GTrackerDashboard:
    """Main dashboard class for G-Tracker autonomous system"""
    
    def __init__(self):
        self.data_loader = GTrackerDataLoader()
        self.analysis_engine = GTrackerAnalysisEngine(self.data_loader)
        self.ml_manager = MLModelManager(self.data_loader)
        
        # Initialize session state
        if 'data_loaded' not in st.session_state:
            st.session_state.data_loaded = False
        if 'last_refresh' not in st.session_state:
            st.session_state.last_refresh = None
    
    def load_data(self):
        """Load and cache data"""
        try:
            with st.spinner("Loading project data..."):
                self.data = self.analysis_engine.load_and_prepare_data()
                st.session_state.data_loaded = True
                st.session_state.last_refresh = datetime.datetime.now()
                return True
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return False
    
    def render_sidebar(self):
        """Render sidebar with controls"""
        st.sidebar.title("🎛️ Control Panel")
        
        # Data refresh
        if st.sidebar.button("🔄 Refresh Data", key="refresh_data_btn"):
            self.load_data()
            st.experimental_rerun()
        
        # Show last refresh time
        if st.session_state.last_refresh:
            st.sidebar.info(f"Last refresh: {st.session_state.last_refresh.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Filters
        st.sidebar.subheader("📊 Filters")
        
        if hasattr(self, 'data'):
            # Initialize date_range to None
            date_range = None
            
            # Contractor filter
            contractors = ['All'] + list(self.data['Contractor Name'].unique())
            selected_contractor = st.sidebar.selectbox("Contractor", contractors)
            
            # Area filter
            areas = ['All'] + list(self.data['Area Code'].unique())
            selected_area = st.sidebar.selectbox("Area", areas)
            
            # Date range - simplified approach to avoid type checking issues
            date_range = None
            if 'Doc Date' in self.data.columns:
                try:
                    # Simple approach: try to extract some reasonable date range
                    # If it fails, just skip date filtering
                    from datetime import date, timedelta
                    
                    # Use a reasonable default date range (last 30 days)
                    end_date = date.today()
                    start_date = end_date - timedelta(days=30)
                    
                    date_range = st.sidebar.date_input(
                        "Date Range",
                        value=(start_date, end_date),
                        help="Date filtering may be limited due to data format"
                    )
                except Exception:
                    # If anything fails, just don't show date picker
                    st.sidebar.info("Date filtering temporarily unavailable")
            
            return {
                'contractor': selected_contractor,
                'area': selected_area,
                'date_range': date_range
            }
        
        return {}
    
    def apply_filters(self, filters: Dict) -> pd.DataFrame:
        """Apply filters to data"""
        # Ensure data is available
        if not hasattr(self, 'data') or self.data is None:
            # Try to load data if not available
            if not self.load_data():
                # If loading fails, return empty dataframe
                return pd.DataFrame()
        
        # Ensure we're working with a DataFrame
        if not isinstance(self.data, pd.DataFrame):
            return pd.DataFrame()
            
        filtered_data = self.data.copy()
        
        if filters.get('contractor') and filters['contractor'] != 'All':
            filtered_data = filtered_data[filtered_data['Contractor Name'] == filters['contractor']]
        
        if filters.get('area') and filters['area'] != 'All':
            filtered_data = filtered_data[filtered_data['Area Code'] == filters['area']]
        
        # Apply date range filter with error handling
        if (filters.get('date_range') and 
            isinstance(filtered_data, pd.DataFrame) and 
            'Doc Date' in filtered_data.columns and
            filters['date_range'] is not None):
            try:
                start_date, end_date = filters['date_range']
                # Convert date objects to datetime for proper comparison
                start_datetime = pd.to_datetime(start_date)
                end_datetime = pd.to_datetime(end_date)
                filtered_data = filtered_data[
                    (filtered_data['Doc Date'] >= start_datetime) &
                    (filtered_data['Doc Date'] <= end_datetime)
                ]
            except Exception:
                # If date filtering fails, just skip it
                pass
        
        # Ensure we return a DataFrame
        if isinstance(filtered_data, pd.DataFrame):
            return filtered_data
        else:
            return pd.DataFrame()
    
    def render_kpi_cards(self, data: pd.DataFrame):
        """Render KPI cards"""
        st.subheader("📈 Key Performance Indicators")
        
        # Calculate KPIs
        kpis = self.analysis_engine.calculate_all_kpis()
        
        # Create columns for KPI cards
        cols = st.columns(len(kpis))
        
        for i, (kpi_name, kpi) in enumerate(kpis.items()):
            with cols[i]:
                # Color based on status
                color_map = {
                    'excellent': '#28a745',
                    'good': '#17a2b8',
                    'warning': '#ffc107',
                    'critical': '#dc3545'
                }
                color = color_map.get(kpi.status, '#6c757d')
                
                # Render card
                st.markdown(f"""
                <div style="
                    background-color: white;
                    padding: 1rem;
                    border-radius: 0.5rem;
                    border-left: 4px solid {color};
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                ">
                    <h4 style="margin: 0; color: #333;">{kpi.name}</h4>
                    <h2 style="margin: 0.5rem 0; color: {color};">{kpi.value:.1f}</h2>
                    <p style="margin: 0; font-size: 0.9rem; color: #666;">{kpi.status.title()}</p>
                </div>
                """, unsafe_allow_html=True)
    
    def render_progress_overview(self, data: pd.DataFrame):
        """Render progress overview charts"""
        st.subheader("📊 Progress Overview")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Overall progress gauge
            avg_progress = data['Actual Percentage'].mean()
            
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = avg_progress,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Overall Progress (%)"},
                delta = {'reference': data['Last Accum %'].mean()},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 50], 'color': "lightgray"},
                        {'range': [50, 80], 'color': "gray"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 90
                    }
                }
            ))
            fig_gauge.update_layout(height=400)
            st.plotly_chart(fig_gauge, use_container_width=True)
        
        with col2:
            # Progress by area
            area_progress = data.groupby('Area Code')['Actual Percentage'].mean().reset_index()
            
            fig_bar = px.bar(
                area_progress,
                x='Area Code',
                y='Actual Percentage',
                title="Progress by Area",
                color='Actual Percentage',
                color_continuous_scale='Viridis'
            )
            fig_bar.update_layout(height=400)
            st.plotly_chart(fig_bar, use_container_width=True)
    
    def render_contractor_performance(self, data: pd.DataFrame):
        """Render contractor performance analysis"""
        st.subheader("👷 Contractor Performance")
        
        contractor_perf = get_contractor_performance(data)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Performance score chart
            fig_perf = px.bar(
                contractor_perf.reset_index(),
                x='Contractor Name',
                y='Performance_Score',
                title="Contractor Performance Scores",
                color='Performance_Score',
                color_continuous_scale='RdYlGn'
            )
            fig_perf.update_xaxes(tickangle=45)
            st.plotly_chart(fig_perf, use_container_width=True)
        
        with col2:
            # Efficiency vs Quality scatter
            fig_scatter = px.scatter(
                contractor_perf.reset_index(),
                x='MH_Efficiency',
                y='Quality_Indicator',
                size='Budget Man Hour',
                color='Performance_Score',
                hover_name='Contractor Name',
                title="Efficiency vs Quality",
                color_continuous_scale='RdYlGn'
            )
            st.plotly_chart(fig_scatter, use_container_width=True)
        
        # Performance table
        st.subheader("📋 Detailed Performance Metrics")
        st.dataframe(contractor_perf.round(2), use_container_width=True)
    
    def render_bottlenecks_analysis(self, data: pd.DataFrame):
        """Render bottlenecks and issues analysis"""
        st.subheader("🚨 Bottlenecks & Issues")
        
        bottlenecks = self.analysis_engine.identify_bottlenecks()
        
        if bottlenecks:
            # Create bottlenecks dataframe
            bottleneck_df = pd.DataFrame(bottlenecks)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Issues by severity
                severity_counts = bottleneck_df['severity'].value_counts()
                fig_pie = px.pie(
                    values=severity_counts.values,
                    names=severity_counts.index,
                    title="Issues by Severity"
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # Issues by type
                issue_types = []
                for issues in bottleneck_df['issues']:
                    issue_types.extend(issues)
                
                issue_counts = pd.Series(issue_types).value_counts()
                fig_bar = px.bar(
                    x=issue_counts.index,
                    y=issue_counts.values,
                    title="Issues by Type"
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            
            # Bottlenecks table
            st.subheader("📋 Detailed Bottlenecks")
            display_columns = ['activity', 'area', 'contractor', 'severity', 'progress_variance', 'efficiency']
            st.dataframe(
                bottleneck_df[display_columns].round(2),
                use_container_width=True
            )
        else:
            st.success("✅ No significant bottlenecks detected!")
    
    def render_predictions(self, data: pd.DataFrame):
        """Render ML predictions and forecasts"""
        st.subheader("🔮 Predictive Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Progress Forecast")
            
            try:
                # Train model if not exists
                if 'progress_prediction_Actual Percentage' not in self.ml_manager.models:
                    with st.spinner("Training progress prediction model..."):
                        self.ml_manager.train_progress_prediction_model()
                
                # Get future predictions
                future_progress = self.ml_manager.predict_future_progress(days_ahead=30)
                
                if not future_progress.empty:
                    fig_forecast = go.Figure()
                    
                    fig_forecast.add_trace(go.Scatter(
                        x=future_progress['date'],
                        y=future_progress['predicted_progress'],
                        mode='lines+markers',
                        name='Predicted Progress',
                        line=dict(color='blue')
                    ))
                    
                    fig_forecast.add_trace(go.Scatter(
                        x=future_progress['date'],
                        y=future_progress['max_progress'],
                        fill=None,
                        mode='lines',
                        line_color='rgba(0,0,0,0)',
                        showlegend=False
                    ))
                    
                    fig_forecast.add_trace(go.Scatter(
                        x=future_progress['date'],
                        y=future_progress['min_progress'],
                        fill='tonexty',
                        mode='lines',
                        line_color='rgba(0,0,0,0)',
                        name='Confidence Interval',
                        fillcolor='rgba(0,100,200,0.2)'
                    ))
                    
                    fig_forecast.update_layout(
                        title="30-Day Progress Forecast",
                        xaxis_title="Date",
                        yaxis_title="Progress (%)"
                    )
                    
                    st.plotly_chart(fig_forecast, use_container_width=True)
                else:
                    st.warning("Unable to generate progress forecast")
                    
            except Exception as e:
                st.error(f"Error generating forecast: {str(e)}")
        
        with col2:
            st.subheader("⚠️ Risk Assessment")
            
            try:
                # Train risk model if not exists
                if 'risk_classification' not in self.ml_manager.models:
                    with st.spinner("Training risk classification model..."):
                        self.ml_manager.train_risk_classification_model()
                
                # Get risk activities
                risk_activities = self.ml_manager.identify_risk_activities(threshold=0.5)
                
                if not risk_activities.empty:
                    # Risk distribution
                    risk_cut = pd.cut(
                        risk_activities['Risk_Score'],
                        bins=[0, 0.3, 0.6, 1.0],
                        labels=['Low', 'Medium', 'High']
                    )
                    risk_counts = pd.Series(risk_cut).value_counts()
                    
                    fig_risk = px.pie(
                        values=risk_counts.values,
                        names=risk_counts.index,
                        title="Risk Distribution",
                        color_discrete_map={
                            'Low': '#28a745',
                            'Medium': '#ffc107',
                            'High': '#dc3545'
                        }
                    )
                    st.plotly_chart(fig_risk, use_container_width=True)
                    
                    # Top risk activities
                    st.subheader("🔴 High-Risk Activities")
                    top_risks = risk_activities.head(10)[['Activity Description', 'Risk_Score']]
                    st.dataframe(top_risks.round(3), use_container_width=True)
                else:
                    st.success("✅ No high-risk activities identified!")
                    
            except Exception as e:
                st.error(f"Error in risk assessment: {str(e)}")
    
    def render_recommendations(self, data: pd.DataFrame):
        """Render AI-generated recommendations"""
        st.subheader("💡 AI Recommendations")
        
        recommendations = self.analysis_engine.generate_recommendations()
        
        if recommendations:
            # Group by priority
            high_priority = [r for r in recommendations if r.get('priority') == 'high']
            medium_priority = [r for r in recommendations if r.get('priority') == 'medium']
            
            if high_priority:
                st.subheader("🔴 High Priority")
                for rec in high_priority:
                    st.error(f"**{rec['category'].title()}**: {rec['description']}")
            
            if medium_priority:
                st.subheader("🟡 Medium Priority")
                for rec in medium_priority:
                    st.warning(f"**{rec['category'].title()}**: {rec['description']}")
        else:
            st.success("✅ No critical recommendations at this time!")
    
    def render_data_export(self, data: pd.DataFrame):
        """Render data export options"""
        st.subheader("📥 Data Export")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Export Analysis Report", key="export_report_btn"):
                try:
                    report_path = self.analysis_engine.export_analysis_report()
                    st.success(f"Report exported to: {report_path}")
                except Exception as e:
                    st.error(f"Export failed: {str(e)}")
        
        with col2:
            if st.button("🤖 Save ML Models", key="save_models_btn"):
                try:
                    model_path = self.ml_manager.save_models()
                    st.success(f"Models saved to: {model_path}")
                except Exception as e:
                    st.error(f"Save failed: {str(e)}")
        
        with col3:
            if st.button("📄 Export Processed Data", key="export_data_btn"):
                try:
                    data_path = self.data_loader.export_processed_data()
                    st.success(f"Data exported to: {data_path}")
                except Exception as e:
                    st.error(f"Export failed: {str(e)}")
    
    def run(self):
        """Main dashboard application"""
        # Header
        st.title("🚀 G-Tracker Autonomous Project Management System")
        st.markdown("**Garuda LNG Project - Real-time Analytics & Predictive Insights**")
        
        # Sidebar
        filters = self.render_sidebar()
        
        # Load data if not loaded
        if not st.session_state.data_loaded or not hasattr(self, 'data'):
            if not self.load_data():
                st.error("🚨 Failed to load project data. Please check the data file and try refreshing.")
                st.stop()
        
        # Apply filters
        filtered_data = self.apply_filters(filters)
        
        # Check if we have data to display
        if filtered_data.empty:
            st.warning("📋 No data available to display. Please check your filters or data source.")
            return
        
        # Main content tabs
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "📈 Overview", "👷 Performance", "🚨 Issues", 
            "🔮 Predictions", "💡 Recommendations", "📥 Export"
        ])
        
        with tab1:
            self.render_kpi_cards(filtered_data)
            st.divider()
            self.render_progress_overview(filtered_data)
        
        with tab2:
            self.render_contractor_performance(filtered_data)
        
        with tab3:
            self.render_bottlenecks_analysis(filtered_data)
        
        with tab4:
            self.render_predictions(filtered_data)
        
        with tab5:
            self.render_recommendations(filtered_data)
        
        with tab6:
            self.render_data_export(filtered_data)

# Run the dashboard
if __name__ == "__main__":
    dashboard = GTrackerDashboard()
    dashboard.run()