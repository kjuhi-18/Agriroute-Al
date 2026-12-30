# Machine Learning Model Comparison and Forecasting Report

## 1. Project Overview

The objective of this work is to forecast market prices for onion, potato and tomato using historical agricultural market price data from Maharashtra.

Four forecasting approaches were evaluated:

- Naive Baseline
- ARIMA
- Random Forest
- XGBoost

## 2. Model Evaluation

Models were evaluated using chronological 80:20 train-test splitting.

The evaluation metrics used were:

- MAE: Mean Absolute Error
- RMSE: Root Mean Squared Error
- WAPE: Weighted Absolute Percentage Error

## 3. Best Model Results

| Crop | Best Model | MAE | RMSE | WAPE |
|---|---|---:|---:|---:|
| Onion | ARIMA | 84.23 | 111.96 | 6.58% |
| Potato | ARIMA | 58.77 | 80.29 | 4.81% |
| Tomato | ARIMA | 166.37 | 301.44 | 10.93% |

ARIMA achieved the lowest WAPE for all three crops among the evaluated models.

Potato showed the lowest forecasting error, while tomato showed the highest forecasting error.

## 4. Forecasting Output

Seven future forecast steps were generated for each crop using the final ARIMA models.

| Crop | First Forecast | Seventh Forecast |
|---|---:|---:|
| Onion | ₹930.85 | ₹929.12 |
| Potato | ₹1090.99 | ₹1090.96 |
| Tomato | ₹1498.77 | ₹1499.01 |

Prices use the same units as the original Modal_Price column.

## 5. Model Limitations

1. The models rely primarily on historical market prices.
2. External factors such as rainfall, weather, transportation costs and sudden supply changes are not included.
3. The dataset contains gaps between reporting dates.
4. ARIMA forecasts become nearly constant over longer forecast horizons.
5. Random Forest and XGBoost may require further hyperparameter tuning.
6. Forecasts cannot account for unexpected market disruptions.

## 6. Forecast Uncertainty

The forecasts are estimates based on historical observations and are not guaranteed future market prices.

The evaluation errors indicate that forecast accuracy differs between crops.

Tomato has higher prediction errors than onion and potato.

Future predictions may become less reliable when unexpected market changes occur or when the forecast horizon increases.

## 7. Potential Improvements

- Tune ARIMA parameters separately for each crop.
- Explore seasonal forecasting models.
- Include weather and market arrival information when available.
- Evaluate longer-term forecasting performance.
- Generate prediction intervals to communicate forecast uncertainty.

## 8. Conclusion

ARIMA performed best among the four evaluated approaches for onion, potato and tomato.

The trained models and forecast outputs have been saved for further use in the AgriRoute AI project.

The results provide an initial statistical forecasting foundation for agricultural market price intelligence.