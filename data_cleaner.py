import streamlit as st
import pandas as pd

st.sidebar.title("All pages")
page_selection = st.sidebar.radio("Pick your page", ["cleaning of dataset", "Customize dataset", "graphs/chart"])

# ===================== CLEANING OF DATASET =====================
if page_selection == "cleaning of dataset":
    st.markdown("<h1 style='text-align: center; color: #4B8BBE;'>cleaning of dataset</h1>", unsafe_allow_html=True)
    st.markdown("----")
    data_file = st.file_uploader("Place your file in CSV format", type=['csv'])

    if data_file is not None:
        df = pd.read_csv(data_file)
        
        st.subheader("Uploaded Data")
        st.dataframe(df.head(10), hide_index=True, use_container_width=True)

        st.subheader("Descriptive Statistics")
        st.dataframe(df.describe(), use_container_width=True)

        # Column selection
        st.subheader("Select Columns to Include")
        selected_cols = {}
        for i in df.columns:
            selected = st.checkbox(f'{i}', value=True, key=f"select_{i}")
            selected_cols[i] = selected

        included_columns = [col for col, checked in selected_cols.items() if checked]
        c = df[included_columns].copy()

        # Data type conversion
        st.title("Change the Datatype of Columns")
        for i in included_columns:
            st.write(f"Current Datatype of **{i}**: `{c[i].dtype}`")

        st.subheader("Selected Data Preview")
        st.dataframe(c.head(10), hide_index=True, use_container_width=True)

        data_type_option = {}
        for i in included_columns:
            selected = st.radio(
                f"Select datatype for {i}",
                ["int64", "datetime64", "float64", "object"],
                index=None,
                key=f"radio_dtype_{i}"
            )
            data_type_option[i] = selected

        for key, value in data_type_option.items():
            if value is not None:
                try:
                    if value == "datetime64":
                        c[key] = pd.to_datetime(c[key], errors="coerce")
                    else:
                        c[key] = c[key].astype(value)
                except Exception as e:
                    st.error(f"Cannot convert {key} to {value}: {e}")

        st.subheader("Updated Data Types")
        for i in included_columns:
            st.write(f"Datatype of **{i}**: `{c[i].dtype}`")

        # Null value handling
        st.title(" Handling Blank (Null) Values")
        any_null = False

        for i in included_columns:
            null_count = c[i].isnull().sum()
            if null_count >= 1:
                any_null = True
                st.write(f" Column **{i}** has `{null_count}` null values.")
                checking_box = st.checkbox("Do you want to replace null values?", key=f"checkbox_null_{i}")
                if checking_box:
                    choose_mode = st.radio(
                        "Choose method to fill nulls:",
                        ["Mode", "Median", "Mean"],
                        key=f"radio_null_{i}"
                    )

                    if choose_mode == "Mode":
                        c[i].fillna(c[i].mode()[0], inplace=True)
                    elif choose_mode == "Median":
                        c[i].fillna(c[i].median(), inplace=True)
                    elif choose_mode == "Mean":
                        c[i].fillna(c[i].mean(), inplace=True)
                    else:
                        st.warning("Kindly select a valid option.")

        if not any_null:
            st.success("No null columns are there.")

        st.subheader("Final Data Preview")
        dataframe_to_csv = c.to_csv(index=False)
        st.markdown(
        """
        <style>
        .stDownloadButton > button {
            background-color: #FF0000; /* Red background */
            color: white; /* White text color */
            border-radius: 10px; /* Rounded corners */
            padding: 0.5em 1em; /* Adjust padding as needed */
        }
        </style>
        """,
        unsafe_allow_html=True
    )

        st.download_button(label="Download CSV", data=dataframe_to_csv, file_name="final_data.csv", mime="text/csv")
        st.dataframe(c, hide_index=True, use_container_width=True)


# ===================== GRAPH PAGE =====================
elif page_selection == "graphs/chart":
    st.title("Create Your visualistation ")
    st.markdown("---")
    cleaned_file = st.file_uploader("Upload the clean dataset")
    if cleaned_file is not None:
        cleaned_dataframe = pd.read_csv(cleaned_file)
        st.write("Select columns on both plane")
        select_1 = st.selectbox("x- axis column", list(cleaned_dataframe.columns))
        st.write("Y-axis")  
        select_2 = st.selectbox("y-axis column", list(cleaned_dataframe.columns))
        Your_chart_type = st.selectbox("Chart selection", ["histogram", "line-chart", "bar-chart", "area-chart"])

        import matplotlib.pyplot as plt 
        if select_1 == select_2 :
            st.error("Same column were selected")
        else :
            selected_dataframe = cleaned_dataframe[[select_1, select_2]]
            st.write("selected dataframe")
            st.dataframe(selected_dataframe, use_container_width=True, hide_index=True)

            if Your_chart_type == "line-chart":
                st.line_chart(selected_dataframe.set_index(select_1))
            elif Your_chart_type == "bar-chart":
                st.bar_chart(selected_dataframe.set_index(select_1))
            elif Your_chart_type == "area-chart":
                st.area_chart(selected_dataframe.set_index(select_1))
            elif Your_chart_type == "histogram":
                fig, ax = plt.subplots()
                ax.hist(cleaned_dataframe[select_2].dropna(), bins=20)
                st.pyplot(fig)
            else:
                st.write("No Chart is select for the visualisation")


# ===================== CUSTOMIZE DATASET =====================
elif page_selection == "Customize dataset":
    st.title('Customize your dataset')
    cleaned_filed = st.file_uploader("Upload yur dataset here", type=['csv'])
    if cleaned_filed is not None:
        cleaned_filed = pd.read_csv(cleaned_filed)

        mask, mask_1 = None, None
        columns = cleaned_filed.columns

        for i in columns:
            if cleaned_filed[i].dtype == 'int64' or cleaned_filed[i].dtype == 'float64':
                st.subheader(f"{i}")
                selected_choice = st.selectbox("Customize y/n?", ["yes", "no"], key=f"{i}_choice")
                if selected_choice == "yes":
                    max_value = cleaned_filed[i].max()
                    min_value = cleaned_filed[i].min()
                    x = st.slider("Pick minimum value", min_value, max_value, key=f"{i}_min")
                    y = st.slider("Pick maximum value", min_value, max_value, key=f"{i}_max")
                    
                    if x == y and x == 0:
                        mask = cleaned_filed[cleaned_filed[i] == x]
                    elif x != y:
                        mask_1 = cleaned_filed[(cleaned_filed[i] >= x) & (cleaned_filed[i] <= y)]
                    else:
                        pass 

        st.write('customize with the columns dataset')
        if mask is not None:
            st.dataframe(mask, use_container_width=True)
        elif mask_1 is not None:
            st.dataframe(mask_1, use_container_width=True)
        else:
            st.write("There is no change in the data you provided")       

        # Query on specific columns 
        for j in columns:
            if cleaned_filed[j].dtype == 'object':
                categories = cleaned_filed[j].unique()
                st.write(f"{j}")
                selected_categories = st.multiselect("categories", categories, key=f"{j}_cat")
                if  len(selected_categories) > 4:
                    st.error("MORE THAN 4 NOT ALLOWED")
                elif 1 <= len(selected_categories) <= 3:
                    cleaned_filed = cleaned_filed[cleaned_filed[j].isin(selected_categories)]
                else:
                    pass

        # with selected categories dataframe
        st.write("With selected categories")
        st.dataframe(cleaned_filed, use_container_width=True)
             

        # Adding grouping and aggregation
        st.subheader("Group by with Aggregation function")

        group_objects = []
        for i in columns:
            if cleaned_filed[i].dtype == "object":
                if st.checkbox(f"Group by {i}"):
                    group_objects.append(i)

        numeric_columns = [i for i in columns if cleaned_filed[i].dtype in ["int64", "float64"]]
        agg_col = st.selectbox("Aggregated by", numeric_columns) if numeric_columns else None

        aggregated_function = st.selectbox("Aggregated function", ["sum", "mean", "min", "max"])

        if group_objects and agg_col:
            h = cleaned_filed.groupby(group_objects)[agg_col].agg(aggregated_function).reset_index()
            st.write("Group Result:")
            st.dataframe(h, use_container_width=True, hide_index=True)


    
        
  




