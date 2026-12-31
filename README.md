# Auspify | Netflix catalog analysis

Extract the whole ZIP first. Open Netflix_Report.pdf for a six-page summary or report.html for the offline interactive dashboard. In section 5 select a format and expand the categories. Each numbered folder includes a screenshot and the underlying CSV results.

## Open the dashboard on Windows
Double-click report.html to view the saved results. After installing the dependencies below, run `python analysis.py` or double-click Run_Analysis.cmd to refresh the dashboard and open it automatically in your default browser. Use `python analysis.py --no-browser` to refresh the files without opening a browser.

## Reproduce the analysis
Use Python 3.11 or newer. In the extracted folder run

    python -m pip install -r requirements.txt
    python analysis.py

Alternatively open Netflix_Analysis.ipynb in Jupyter and run all six cells in order. Both routes regenerate the CSV outputs and report.html. Python and pandas perform the analysis. The chart template uses HTML, CSS and JavaScript. The PDF and screenshots are static exports. The written findings and validation totals refer to this specific snapshot.

## How to interpret the results
1. Dataset.csv is the original input. The first record wins when every field except ID matches. Review the four excluded rows in duplicate_log.csv. Import titles as text to preserve date-like names.
2. Count each series once. Percentages divide by 8,786 retained titles.
3. Exclude 287 missing country labels. The source provides one country per title and does not show availability by market.
4. Include every release year from 1925 to 2021. Growth is blank for the first year and after a zero base. The snapshot ends September 25, 2021.
5. Count each genre once per title. Genre shares may sum to more than 100%. Rating and genre percentages use each format as the denominator.
6. Compare release year with year added. Summarize minutes and seasons separately. Recommendations require viewer data for evaluation.
