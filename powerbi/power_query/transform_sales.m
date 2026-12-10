// ============================================================================
// Power Query (M) Ingestion Script for Power BI
// Supports CSV Star Schema (default) or Oracle Database Connection
// Parameter: pProjectRoot (e.g. "C:\Users\acer\.gemini\antigravity\scratch\sales-performance-dashboard")
// ============================================================================

let
    // Option A: Load Cleaned Star Schema CSVs produced by src/clean_retail_data.py
    SourceFolder = pProjectRoot & "\data\processed\",

    LoadFactSales = let
        Csv = Csv.Document(File.Contents(SourceFolder & "fact_sales.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
        Promoted = Table.PromoteHeaders(Csv, [PromoteAllScalars=true]),
        Typed = Table.TransformColumnTypes(Promoted, {
            {"sales_fact_id", Int64.Type},
            {"order_id", type text},
            {"line_item_no", Int64.Type},
            {"date_key", Int64.Type},
            {"customer_key", Int64.Type},
            {"product_key", Int64.Type},
            {"region_key", Int64.Type},
            {"sales_channel", type text},
            {"quantity", Int64.Type},
            {"unit_price", Currency.Type},
            {"discount_pct", type number},
            {"gross_amount", Currency.Type},
            {"net_sales_amount", Currency.Type},
            {"cost_amount", Currency.Type},
            {"profit_amount", Currency.Type},
            {"is_return", Int64.Type}
        })
    in
        Typed,

    // Option B (Reference): Oracle Database Direct Connection
    // Replace <HOST>:<PORT>/<SERVICE> and schema name when connecting directly to Oracle
    /*
    OracleSource = Oracle.Database("localhost:1521/FREEPDB1", [HierarchicalNavigation=true]),
    SchemaNav = OracleSource{[Schema="RETAIL_DW"]}[Data],
    FactFromOracle = SchemaNav{[Name="FACT_SALES"]}[Data]
    */
    Result = LoadFactSales
in
    Result
