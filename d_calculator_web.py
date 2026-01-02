#-------------------------------------------------------------------------------
# d_calculator_web.py
import streamlit as st
import datetime
import pandas as pd
from collections import defaultdict
from io import BytesIO
import time

class DCalculatorWeb:
    def __init__(self):
        # Initialize memoization dictionary with base values
        self.memo = {4: 2, 5: 3, 6: 4, 7: 5}
        self.decompositions = {
            4: [([4], 2)],
            5: [([5], 3)],
            6: [([6], 4)],
            7: [([7], 5)]
        }

        # Initialize session state
        if 'history' not in st.session_state:
            st.session_state.history = []
        if 'precomputed_up_to' not in st.session_state:
            st.session_state.precomputed_up_to = 1000
            self.precompute_d_values(st.session_state.precomputed_up_to)

    def precompute_d_values(self, max_n=1000):
        """Precompute D values up to max_n using dynamic programming"""
        for n in range(8, max_n + 1):
            min_val = float('inf')
            best_splits = []

            for i in range(4, n // 2 + 1):
                j = n - i
                if j >= 4:
                    val = self.memo[i] + self.memo[j]
                    if val < min_val:
                        min_val = val
                        best_splits = [(i, j)]
                    elif val == min_val:
                        best_splits.append((i, j))

            self.memo[n] = min_val

            all_decomps = []
            for i, j in best_splits:
                for decomp_i, _ in self.decompositions[i]:
                    for decomp_j, _ in self.decompositions[j]:
                        combined = decomp_i + decomp_j
                        combined.sort()
                        all_decomps.append((combined, min_val))

            unique_decomps = []
            seen = set()
            for decomp, val in all_decomps:
                decomp_tuple = tuple(decomp)
                if decomp_tuple not in seen:
                    seen.add(decomp_tuple)
                    unique_decomps.append((decomp, val))

            self.decompositions[n] = unique_decomps[:20]

    def compute_single_d(self, n):
        """Compute D(n) for a single value beyond precomputed range"""
        if n in self.memo:
            return self.memo[n]

        min_val = float('inf')

        for i in range(4, n // 2 + 1):
            j = n - i
            if j >= 4:
                val_i = self.d_function(i)
                val_j = self.d_function(j)
                val = val_i + val_j
                if val < min_val:
                    min_val = val

        self.memo[n] = min_val
        return min_val

    def d_function(self, n):
        """Get D(n) from memoized values"""
        if n in self.memo:
            return self.memo[n]
        else:
            return self.compute_single_d(n)

    def find_decompositions_fast(self, n):
        """Find decompositions quickly using stored values"""
        if n in self.decompositions:
            return self.decompositions[n]

        min_val = self.d_function(n)
        decomps = []

        for i in range(4, n // 2 + 1):
            j = n - i
            if j >= 4:
                if self.d_function(i) + self.d_function(j) == min_val:
                    decomp_i = self.find_decompositions_fast(i)
                    decomp_j = self.find_decompositions_fast(j)

                    for d1, _ in decomp_i[:2]:
                        for d2, _ in decomp_j[:2]:
                            combined = d1 + d2
                            combined.sort()
                            decomps.append((combined, min_val))

        unique_decomps = []
        seen = set()
        for decomp, val in decomps:
            decomp_tuple = tuple(decomp)
            if decomp_tuple not in seen:
                seen.add(decomp_tuple)
                unique_decomps.append((decomp, val))

        self.decompositions[n] = unique_decomps[:10]
        return self.decompositions[n]

    def calculate_d(self, n):
        """Calculate D(n) for given n"""
        start_time = time.time()

        if n <= st.session_state.precomputed_up_to:
            result = self.memo[n]
            decomps = self.decompositions[n]
            calc_type = "Precomputed"
        else:
            result = self.compute_single_d(n)
            decomps = self.find_decompositions_fast(n)
            calc_type = "Computed"

        end_time = time.time()
        calc_time = end_time - start_time

        return {
            'n': n,
            'result': result,
            'decompositions': decomps,
            'calc_time': calc_time,
            'calc_type': calc_type,
            'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

def main():
    st.set_page_config(
        page_title="D(n) Function Calculator",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1a1a2e;
        text-align: center;
        margin-bottom: 2rem;
    }
    .result-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .stButton button {
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

    # Create calculator instance
    calculator = DCalculatorWeb()

    # Sidebar
    with st.sidebar:
        st.title("⚙️ Settings")

        st.markdown("### Quick Calculate")
        quick_cols = st.columns(3)
        quick_values = [4, 5, 6, 7, 8, 10, 12, 16, 20, 50, 100, 500]
        for i, n in enumerate(quick_values):
            with quick_cols[i % 3]:
                if st.button(f"n={n}"):
                    st.session_state.selected_n = n

        st.markdown("---")

        # Precomputation settings
        st.markdown("### Precomputation")
        new_max = st.number_input("Precompute up to n:",
                                 min_value=100,
                                 max_value=5000,
                                 value=st.session_state.precomputed_up_to,
                                 step=100)
        if st.button("Update Precomputation") and new_max != st.session_state.precomputed_up_to:
            with st.spinner(f"Precomputing up to n={new_max}..."):
                calculator.precompute_d_values(new_max)
                st.session_state.precomputed_up_to = new_max
            st.success(f"Precomputed up to n={new_max}")

    # Main content
    st.markdown('<h1 class="main-header">🎯 D(n) Function Calculator</h1>', unsafe_allow_html=True)
    st.markdown("*Developed by: Professor Dr. Safa A. Najim • Version 3.0 • 2026*")

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Calculator", "📜 History", "💾 Export", "ℹ️ About"])

    with tab1:
        # Input section
        col1, col2 = st.columns([2, 1])

        with col1:
            n_input = st.number_input("Enter value of n (n ≥ 4):",
                                     min_value=4,
                                     value=st.session_state.get('selected_n', 8),
                                     step=1,
                                     key="n_input")

            if st.button("🚀 Calculate D(n)", type="primary", use_container_width=True):
                if n_input < 4:
                    st.error("n must be ≥ 4")
                else:
                    with st.spinner("Calculating..."):
                        result = calculator.calculate_d(int(n_input))

                        # Display result
                        st.markdown(f"### 📈 Result: D({result['n']}) = **{result['result']}**")
                        st.caption(f"*{result['calc_type']} • Time: {result['calc_time']:.6f}s*")

                        # Display decompositions
                        st.markdown("### 🔍 Optimal Decompositions:")
                        decomps_text = ""
                        for i, (decomp_parts, value) in enumerate(result['decompositions'][:10], 1):
                            decomp_str = " + ".join(str(x) for x in decomp_parts)
                            d_values = " + ".join([f"D({x})={calculator.memo[x]}" for x in decomp_parts])
                            decomps_text += f"**{i}.** {decomp_str}\n"
                            decomps_text += f"   *D-values: {d_values}*\n"
                            decomps_text += f"   *Sum: {value}*\n\n"

                        st.markdown(decomps_text)

                        # Add to history
                        sample_decomp = ""
                        if result['decompositions']:
                            decomp_parts, _ = result['decompositions'][0]
                            sample_decomp = " + ".join(str(x) for x in decomp_parts)

                        history_entry = {
                            'timestamp': result['timestamp'],
                            'n': result['n'],
                            'D(n)': result['result'],
                            'Decomposition': sample_decomp
                        }
                        st.session_state.history.append(history_entry)

                        # Store current result
                        st.session_state.current_result = result

        with col2:
            st.markdown("### 🎯 Base Values")
            base_df = pd.DataFrame({
                'n': [4, 5, 6, 7],
                'D(n)': [2, 3, 4, 5]
            })
            st.dataframe(base_df, use_container_width=True, hide_index=True)

            st.markdown("### ⚡ Performance")
            st.info(f"**Precomputed up to:** n={st.session_state.precomputed_up_to}")
            st.info(f"**Values stored:** {len(calculator.memo)}")

            if st.session_state.history:
                st.markdown("### 🕐 Recent")
                recent_df = pd.DataFrame(st.session_state.history[-5:])
                st.dataframe(recent_df, use_container_width=True, hide_index=True)

    with tab2:
        st.markdown("### 📜 Computation History")

        if st.session_state.history:
            history_df = pd.DataFrame(st.session_state.history)
            st.dataframe(history_df, use_container_width=True)

            # Export history button
            if st.button("💾 Export History to Excel", use_container_width=True):
                excel_data = BytesIO()
                with pd.ExcelWriter(excel_data, engine='openpyxl') as writer:
                    history_df.to_excel(writer, sheet_name='History', index=False)

                st.download_button(
                    label="📥 Download Excel File",
                    data=excel_data.getvalue(),
                    file_name=f"D_n_history_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        else:
            st.info("No calculation history yet.")

    with tab3:
        st.markdown("### 💾 Export Results")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Export Single Result")
            if 'current_result' in st.session_state:
                result = st.session_state.current_result
                st.info(f"Current: D({result['n']}) = {result['result']}")

                # Prepare data for export
                data = {
                    'n': [result['n']],
                    'D(n)': [result['result']],
                    'Calculation Type': [result['calc_type']],
                    'Time (s)': [f"{result['calc_time']:.6f}"],
                    'Timestamp': [result['timestamp']]
                }

                df = pd.DataFrame(data)

                excel_data = BytesIO()
                with pd.ExcelWriter(excel_data, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='Result', index=False)

                    # Add decompositions sheet
                    decomp_data = []
                    for i, (decomp_parts, value) in enumerate(result['decompositions'][:10], 1):
                        decomp_str = " + ".join(str(x) for x in decomp_parts)
                        d_values = " + ".join([f"D({x})={calculator.memo[x]}" for x in decomp_parts])
                        decomp_data.append([i, decomp_str, d_values, value])

                    decomp_df = pd.DataFrame(decomp_data, columns=['#', 'Decomposition', 'D-values', 'Sum'])
                    decomp_df.to_excel(writer, sheet_name='Decompositions', index=False)

                st.download_button(
                    label="📥 Download Current Result",
                    data=excel_data.getvalue(),
                    file_name=f"D_n_{result['n']}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            else:
                st.warning("No result to export. Calculate a value first.")

        with col2:
            st.markdown("#### Export Range of Values")
            range_cols = st.columns(2)
            with range_cols[0]:
                start_n = st.number_input("From n:", min_value=4, value=4, step=1)
            with range_cols[1]:
                end_n = st.number_input("To n:", min_value=4, value=100, step=1)

            if st.button("📊 Generate Range Export", use_container_width=True):
                if end_n < start_n:
                    st.error("End value must be ≥ start value")
                else:
                    with st.spinner(f"Generating values from {start_n} to {end_n}..."):
                        # Generate data
                        data = []
                        for n in range(start_n, end_n + 1):
                            if n not in calculator.memo:
                                calculator.compute_single_d(n)
                            result = calculator.memo[n]
                            decomp = ""
                            if n in calculator.decompositions and calculator.decompositions[n]:
                                decomp_parts, _ = calculator.decompositions[n][0]
                                decomp = " + ".join(str(x) for x in decomp_parts)

                            data.append([n, result, decomp])

                        df = pd.DataFrame(data, columns=['n', 'D(n)', 'Sample Decomposition'])

                        excel_data = BytesIO()
                        with pd.ExcelWriter(excel_data, engine='openpyxl') as writer:
                            df.to_excel(writer, sheet_name=f'Range_{start_n}_{end_n}', index=False)

                        st.download_button(
                            label="📥 Download Range Data",
                            data=excel_data.getvalue(),
                            file_name=f"D_n_range_{start_n}_{end_n}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )

    with tab4:
        st.markdown("""
        ## ℹ️ About D(n) Function Calculator

        ### 🌟 SOFTWARE OVERVIEW:
        - **Purpose**: Advanced computation of D(n) mathematical function
        - **Algorithm**: Dynamic Programming with Memoization
        - **Performance**: Optimized for speed and memory efficiency
        - **Capabilities**: Handles values up to n=5000

        ### 📊 MATHEMATICAL FOUNDATION:
        - **Base Cases**: D(4)=2, D(5)=3, D(6)=4, D(7)=5
        - **Recursive Definition**: D(n) = min{D(i) + D(j)} for all i,j ≥ 4 where i+j=n
        - **Computation Method**: Bottom-up Dynamic Programming

        ### 👨‍🏫 AUTHOR & CREDITS:
        - **Developed by**: Professor Dr. Safa A. Najim
        - **Year**: 2026
        - **Version**: 3.0 (Web Edition)

        ### 💾 EXPORT CAPABILITIES:
        - Excel Export: Professional formatting with multiple options
        - Range Export: Customizable value ranges
        - History Export: Complete calculation history
        - Decomposition Export: All optimal decompositions included

        ---

        *Thank you for using this software!*
        """)

if __name__ == "__main__":
    main()