import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
import streamlit as st


@st.cache_data
def train_model(df, target, features):
  X = df[features]
  y = df[target]

  model = LinearRegression()
  model.fit(X, y)

  y_pred = model.predict(X)

  result = {
      "target": target,
      "features": features,
      "r2": r2_score(y, y_pred),
      "mse": mean_squared_error(y, y_pred),
      "intercept": model.intercept_,
      "coef": dict(zip(features, model.coef_)),
  }
  return result


if 'df' not in st.session_state:
    st.warning("Nie załadowano jeszcze żadnego pliku")
else:
    df = st.session_state.df
    numeric_cols = df.select_dtypes(include="number").columns.tolist()

    col1, col2 = st.columns(2)
    with col1:
        target = st.selectbox("Cecha docelowa (Y):", numeric_cols)
    with col2:
        features = st.multiselect("Cechy objaśniające (X):", [col for col in numeric_cols if col != target])

    if st.button("Oblicz model"):
        if len(features) == 0:
            st.error("Wybierz przynajmniej jedną cechę objaśniającą (X).")
        else:
            if "current_model" in st.session_state:
                st.session_state.prev_model = st.session_state.current_model

            new_result = train_model(df, target, features)
            st.session_state.current_model = new_result

    if "current_model" in st.session_state:
        col_new, col_old = st.columns(2)

        with col_new:
            st.subheader("Aktualny model")
            res = st.session_state.current_model
            st.write(f"Y: {res['target']}")
            st.write(f"X: {', '.join(res['features'])}")
            st.write(f"R^2: {res['r2']:.4f}")
            st.write(f"MSE: {res['mse']:.4f}")
            st.write(f"Wyraz wolny: {res['intercept']:.4f}")
            st.write("Współczynniki:")
            st.json(res["coef"])

        with col_old:
            st.subheader("Poprzedni model")
            if "prev_model" in st.session_state:
                prev = st.session_state.prev_model
                st.write(f"Y: {prev['target']}")
                st.write(f"X: {', '.join(prev['features'])}")
                st.write(f"R^2: {prev['r2']:.4f}")
                st.write(f"MSE: {prev['mse']:.4f}")
                st.write(f"Wyraz wolny: {prev['intercept']:.4f}")
                st.write("Współczynniki:")
                st.json(prev["coef"])
            else:
                st.info("Brak poprzedniego modelu do porównania.")