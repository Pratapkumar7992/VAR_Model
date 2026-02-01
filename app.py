from flask import Flask,render_template,request
from var_model import run_var_model

app=Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    forecast_table = None
    combined_table = None
    graph_path = None

    if request.method == "POST":
        stocks = request.form.get("stocks")
        stock_list = [s.strip().upper() for s in stocks.split(",")]

        forecast_df, combined_df = run_var_model(stock_list)

        forecast_table = forecast_df.to_html(classes='table table-bordered table-striped', float_format="{:.2f}".format)
        combined_table = combined_df.to_html(classes='table table-bordered table-striped', float_format="{:.2f}".format)
        graph_path = "static/forecast_prices.png"

    return render_template("index.html",
                           forecast_table=forecast_table,
                           combined_table=combined_table,
                           graph_path=graph_path)

if __name__=='__main__':
    app.run(debug=True)