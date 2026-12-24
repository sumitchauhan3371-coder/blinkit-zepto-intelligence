# Desktop reports

**Windows.** Extract the whole ZIP to a short location such as `C:\BasketWatch`. Keep the folders together. Each report includes the same 198 aggregate rows. No database login or CSV reconnection is needed.

## Power BI

Open [BasketWatch.pbip](PowerBI/BasketWatch.pbip) in a current Power BI Desktop. Use **Home → Refresh** to load the model from the embedded data. If Windows does not recognise the project shortcut, open [definition.pbir](PowerBI/BasketWatch.Report/definition.pbir) through Desktop. Keep the sibling report and semantic model folders in place.

On **Brand comparison**, select a brand or a week. Clear filters to see all 5,123 reviews with 4,069 low ratings. On **Complaint mix**, select Refunds & returns. The two shares should read 48.0% and 28.9%. The signed difference is 19.1 points. You can save a PBIX copy from Desktop.

## Tableau

Open [BasketWatch.twbx](Tableau/BasketWatch.twbx) in Tableau Desktop. Leave the TWBX packaged. **Brand comparison** opens with 11 weeks. Change **Weeks to show** to 4 and expect 1,892 reviews with 1,459 low ratings. **Complaint patterns** uses all 11 weeks. It includes eight potential spikes, all exploratory.

## Updating the reports

From the repository root, `python build.py --render-only` regenerates the HTML and overwrites the generated reports using the snapshot. Back up any desktop changes you want to keep. Run `python bi/verify_bi.py` for structural and data checks. See the [validation scope](../docs/methods.md).
