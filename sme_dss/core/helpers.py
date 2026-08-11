import pandas as pd

def read_uploaded_file(uploaded_file):
    """
    Reads a CSV or Excel file and returns a pandas DataFrame.
    """

    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        return pd.read_csv(uploaded_file)

    elif filename.endswith(".xlsx"):
        return pd.read_excel(uploaded_file)

    elif filename.endswith(".xls"):
        return pd.read_excel(uploaded_file)

    else:
        raise ValueError(
            "Unsupported file type. Please upload a CSV or Excel file."
        )
    
def import_dataframe(df, model, field_mapping):
    """
    Imports a DataFrame into any Django model.

    Parameters
    ----------
    df : pandas.DataFrame

    model : Django model

    field_mapping : dict

        Example:

        {
            "Product": "product_name",
            "Qty": "quantity",
            "Amount": "amount",
            "Date": "sale_date"
        }
    """

    imported = 0

    for _, row in df.iterrows():

        data = {}

        for excel_column, model_field in field_mapping.items():

            data[model_field] = row[excel_column]

        model.objects.get_or_create(**data)

        imported += 1

    return imported