#!/usr/bin/env python3
"""
Budget and Expense Tracker - Google Sheets Template Generator
Improved version with separate account sheets and better UX
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import datetime, timedelta

def style_header(ws, row=1, end_col=None):
    """Apply header styling"""
    if end_col is None:
        end_col = ws.max_column
    
    for col in range(1, end_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        cell.font = Font(color="FFFFFF", bold=True, size=11)
        cell.alignment = Alignment(horizontal='center', vertical='center')

def create_categories_sheet(wb):
    """Create Categories sheet - used for dropdowns and category inference"""
    ws = wb.create_sheet("Categories", 0)
    
    ws.append(['Category', 'Subcategory'])
    style_header(ws, row=1, end_col=2)
    
    # Categories - Subcategory must be unique for VLOOKUP
    categories = [
        # Income
        ['Income', 'Salary'],
        ['Income', 'Freelance'],
        ['Income', 'Business Income'],
        ['Income', 'Investment Returns'],
        ['Income', 'Gift Received'],
        ['Income', 'Refund'],
        ['Income', 'Other Income'],
        
        # Food & Dining
        ['Food', 'Groceries'],
        ['Food', 'Restaurants'],
        ['Food', 'Coffee/Tea'],
        ['Food', 'Takeout'],
        ['Food', 'Food Delivery'],
        
        # Transportation
        ['Transportation', 'Fuel'],
        ['Transportation', 'Grab/Taxi'],
        ['Transportation', 'Public Transit'],
        ['Transportation', 'Parking'],
        ['Transportation', 'Toll'],
        ['Transportation', 'Car Maintenance'],
        ['Transportation', 'Car Insurance'],
        
        # Housing
        ['Housing', 'Rent'],
        ['Housing', 'Mortgage'],
        ['Housing', 'Utilities'],
        ['Housing', 'Internet'],
        ['Housing', 'Home Maintenance'],
        ['Housing', 'Property Tax'],
        
        # Shopping
        ['Shopping', 'Clothing'],
        ['Shopping', 'Electronics'],
        ['Shopping', 'Personal Items'],
        ['Shopping', 'Home Goods'],
        ['Shopping', 'Online Shopping'],
        
        # Entertainment
        ['Entertainment', 'Movies'],
        ['Entertainment', 'Games'],
        ['Entertainment', 'Hobbies'],
        ['Entertainment', 'Events/Concerts'],
        ['Entertainment', 'Sports'],
        
        # Health
        ['Health', 'Medical'],
        ['Health', 'Pharmacy'],
        ['Health', 'Dental'],
        ['Health', 'Gym'],
        ['Health', 'Health Insurance'],
        
        # Bills & Subscriptions
        ['Bills', 'Phone Bill'],
        ['Bills', 'Insurance'],
        ['Bills', 'Netflix'],
        ['Bills', 'Spotify'],
        ['Bills', 'Other Subscriptions'],
        
        # Personal Care
        ['Personal', 'Haircut'],
        ['Personal', 'Beauty/Salon'],
        ['Personal', 'Skincare'],
        
        # Education
        ['Education', 'Courses'],
        ['Education', 'Books'],
        ['Education', 'Training'],
        
        # Gifts & Donations
        ['Gifts', 'Gifts Given'],
        ['Gifts', 'Donations'],
        ['Gifts', 'Charity'],
        
        # Transfer
        ['Transfer', 'Account Transfer'],
        ['Transfer', 'Savings Deposit'],
        ['Transfer', 'Investment Deposit'],
        ['Transfer', 'Loan Payment'],
        ['Transfer', 'Credit Card Payment'],
        
        # Other
        ['Other', 'Bank Fees'],
        ['Other', 'ATM Withdrawal'],
        ['Other', 'Uncategorized'],
    ]
    
    for cat in categories:
        ws.append(cat)
    
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 25
    
    print('✓ Categories sheet created')

def create_budget_sheet(wb):
    """Create Budget sheet"""
    ws = wb.create_sheet("Budget")
    
    ws.append(['Subcategory', 'Category', 'Monthly Budget', 'Notes'])
    style_header(ws, row=1, end_col=4)
    
    # Sample budgets - only expenses
    budgets = [
        ['Groceries', '=VLOOKUP(A2,Categories!$B:$A,2,FALSE)', 800, 'Weekly shopping'],
        ['Restaurants', '=VLOOKUP(A3,Categories!$B:$A,2,FALSE)', 400, ''],
        ['Coffee/Tea', '=VLOOKUP(A4,Categories!$B:$A,2,FALSE)', 150, ''],
        ['Fuel', '=VLOOKUP(A5,Categories!$B:$A,2,FALSE)', 300, ''],
        ['Grab/Taxi', '=VLOOKUP(A6,Categories!$B:$A,2,FALSE)', 200, ''],
        ['Rent', '=VLOOKUP(A7,Categories!$B:$A,2,FALSE)', 1500, ''],
        ['Utilities', '=VLOOKUP(A8,Categories!$B:$A,2,FALSE)', 200, ''],
        ['Internet', '=VLOOKUP(A9,Categories!$B:$A,2,FALSE)', 100, ''],
        ['Clothing', '=VLOOKUP(A10,Categories!$B:$A,2,FALSE)', 200, ''],
        ['Movies', '=VLOOKUP(A11,Categories!$B:$A,2,FALSE)', 100, ''],
        ['Gym', '=VLOOKUP(A12,Categories!$B:$A,2,FALSE)', 150, ''],
        ['Phone Bill', '=VLOOKUP(A13,Categories!$B:$A,2,FALSE)', 80, ''],
        ['Netflix', '=VLOOKUP(A14,Categories!$B:$A,2,FALSE)', 50, ''],
    ]
    
    for budget in budgets:
        ws.append(budget)
    
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 20
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 30
    
    for row in range(2, ws.max_row + 1):
        ws.cell(row, 3).number_format = '#,##0.00'
    
    print('✓ Budget sheet created')

def create_transaction_sheet(wb, account_name, sample_data=None):
    """Create a transaction sheet for a specific account"""
    ws = wb.create_sheet(f"{account_name}")
    
    # Headers: Date, Description, Amount (+/-), Subcategory, Category (auto)
    ws.append(['Date', 'Description', 'Amount', 'Subcategory', 'Category'])
    style_header(ws, row=1, end_col=5)
    
    # Add sample data if provided
    if sample_data:
        for trans in sample_data:
            # Add formula for Category column (VLOOKUP based on Subcategory)
            row = [trans[0], trans[1], trans[2], trans[3], f'=IFERROR(VLOOKUP(D{ws.max_row + 1},Categories!$B:$A,2,FALSE),"")']
            ws.append(row)
    
    # Column widths
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 35
    ws.column_dimensions['C'].width = 15
    ws.column_dimensions['D'].width = 25
    ws.column_dimensions['E'].width = 20
    
    # Formatting
    for row in range(2, ws.max_row + 1):
        ws.cell(row, 1).number_format = 'YYYY-MM-DD'
        ws.cell(row, 3).number_format = '#,##0.00'
    
    # Freeze header
    ws.freeze_panes = 'A2'
    
    # Add instruction note
    # Note: Import instructions are in a separate sheet
    
    print(f'✓ {account_name} transactions sheet created')

def create_all_transaction_sheets(wb):
    """Create transaction sheets for each account"""
    today = datetime.now()
    
    # Maybank transactions
    maybank_data = [
        [today - timedelta(days=25), 'Monthly salary', 6000, 'Salary'],
        [today - timedelta(days=24), 'Rent payment', -1500, 'Rent'],
        [today - timedelta(days=22), 'AEON groceries', -120.50, 'Groceries'],
        [today - timedelta(days=18), 'Petronas fuel', -75.00, 'Fuel'],
        [today - timedelta(days=12), '99 Speedmart', -85.20, 'Groceries'],
        [today - timedelta(days=8), 'Transfer to Wise', -500, 'Account Transfer'],
        [today - timedelta(days=5), 'Fitness First', -150, 'Gym'],
    ]
    create_transaction_sheet(wb, 'Maybank', maybank_data)
    
    # Bigpay transactions
    bigpay_data = [
        [today - timedelta(days=20), 'Shopee purchase', -89.90, 'Online Shopping'],
        [today - timedelta(days=10), 'Grab ride', -22.00, 'Grab/Taxi'],
        [today - timedelta(days=3), 'Food delivery', -35.50, 'Food Delivery'],
    ]
    create_transaction_sheet(wb, 'Bigpay', bigpay_data)
    
    # Wise transactions
    wise_data = [
        [today - timedelta(days=8), 'Transfer from Maybank', 500, 'Account Transfer'],
        [today - timedelta(days=3), 'Amazon book purchase', -245.00, 'Books'],
    ]
    create_transaction_sheet(wb, 'Wise', wise_data)
    
    # Cash transactions
    cash_data = [
        [today - timedelta(days=15), 'Mamak lunch', -15.50, 'Restaurants'],
        [today - timedelta(days=1), 'Starbucks coffee', -18.50, 'Coffee/Tea'],
    ]
    create_transaction_sheet(wb, 'Cash', cash_data)

def create_all_transactions_sheet(wb):
    """Create a combined view of all transactions"""
    ws = wb.create_sheet("All Transactions")
    
    ws.merge_cells('A1:F1')
    ws['A1'] = 'Combined View of All Accounts'
    ws['A1'].font = Font(size=14, bold=True, color="1F4E78")
    ws['A1'].alignment = Alignment(horizontal='center')
    
    ws.append([''])
    ws.append(['Date', 'Account', 'Description', 'Amount', 'Subcategory', 'Category'])
    style_header(ws, row=3, end_col=6)
    
    ws.append([''])
    ws.append(['Instructions:'])
    ws.append(['This sheet will aggregate data from all account sheets.'])
    ws.append(['In Google Sheets, you can use QUERY or create a Pivot Table.'])
    ws.append([''])
    ws.append(['Example QUERY formula:'])
    ws.append(['=QUERY({Maybank!A2:E; Bigpay!A2:E; Wise!A2:E; Cash!A2:E}, "SELECT * ORDER BY Col1 DESC")'])
    ws.append([''])
    ws.append(['This will combine all transactions and sort by date (newest first).'])
    
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 15
    ws.column_dimensions['C'].width = 35
    ws.column_dimensions['D'].width = 15
    ws.column_dimensions['E'].width = 25
    ws.column_dimensions['F'].width = 20
    
    print('✓ All Transactions view created')

def create_dashboard_sheet(wb):
    """Create Dashboard sheet"""
    ws = wb.create_sheet("Dashboard")
    
    # Title
    ws.merge_cells('A1:F1')
    ws['A1'] = 'Budget Dashboard'
    ws['A1'].font = Font(size=18, bold=True, color="1F4E78")
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 35
    
    # Current Month Section
    ws['A3'] = 'Current Month Overview'
    ws['A3'].font = Font(size=13, bold=True)
    
    ws.append([''])
    ws.append(['Metric', 'Amount'])
    style_header(ws, row=5, end_col=2)
    
    # Note: In Google Sheets, you'll need to adjust these formulas to aggregate from all account sheets
    ws.append(['Total Income', 'Use QUERY to sum positive amounts'])
    ws.append(['Total Expenses', 'Use QUERY to sum negative amounts'])
    ws.append(['Net Income', '=B6+B7'])
    ws.append(['Total Budget', '=SUM(Budget!C:C)'])
    ws.append(['Budget Used %', '=ABS(B7)/B9'])
    
    ws.cell(10, 2).number_format = '0.0%'
    
    # Account Balances
    ws['A12'] = 'Account Balances'
    ws['A12'].font = Font(size=13, bold=True)
    
    ws.append([''])
    ws.append(['Account', 'Balance'])
    style_header(ws, row=14, end_col=2)
    
    ws.append(['Maybank', '=SUM(Maybank!C:C)'])
    ws.append(['Bigpay', '=SUM(Bigpay!C:C)'])
    ws.append(['Wise', '=SUM(Wise!C:C)'])
    ws.append(['Cash', '=SUM(Cash!C:C)'])
    ws.append(['TOTAL', '=SUM(B15:B18)'])
    
    for row in range(15, 20):
        ws.cell(row, 2).number_format = '#,##0.00'
    
    ws['B19'].font = Font(bold=True)
    
    # Instructions
    ws['A22'] = 'Creating Graphs in Google Sheets:'
    ws['A22'].font = Font(size=12, bold=True)
    ws.append([''])
    ws.append(['1. Create a Pivot Table from "All Transactions" sheet'])
    ws.append(['2. Group by: Date (Month), Subcategory, or Category'])
    ws.append(['3. Values: SUM of Amount'])
    ws.append(['4. Insert Chart: Line (trends), Pie (breakdown), Column (comparisons)'])
    ws.append([''])
    ws.append(['Tip: Use filters to analyze specific time periods or categories'])
    
    # Column widths
    ws.column_dimensions['A'].width = 30
    ws.column_dimensions['B'].width = 15
    
    print('✓ Dashboard sheet created')

def create_import_instructions_sheet(wb):
    """Create instructions for CSV import"""
    ws = wb.create_sheet("Import Instructions")
    
    ws.merge_cells('A1:D1')
    ws['A1'] = 'How to Import Bank CSV Files'
    ws['A1'].font = Font(size=16, bold=True, color="1F4E78")
    ws['A1'].alignment = Alignment(horizontal='center')
    ws.row_dimensions[1].height = 30
    
    ws.append([''])
    ws.append(['Step 1: Download CSV from your bank'])
    ws.append(['Step 2: Open the CSV file and check the format'])
    ws.append(['Step 3: Map the columns:'])
    ws.append(['', '- Date → Column A'])
    ws.append(['', '- Description/Payee → Column B'])
    ws.append(['', '- Amount → Column C (positive for deposits, negative for withdrawals)'])
    ws.append([''])
    ws.append(['Step 4: Copy the data'])
    ws.append(['Step 5: Paste into the appropriate account sheet (Maybank, Bigpay, etc.)'])
    ws.append([''])
    ws.append(['Step 6: Fill in Subcategory column (Column D)'])
    ws.append(['', '- Use the dropdown (will be set up in Google Sheets)'])
    ws.append(['', '- Category will auto-populate based on your selection'])
    ws.append([''])
    ws.append(['Notes:'])
    ws.append(['- Delete sample transactions before importing real data'])
    ws.append(['- Ensure amounts use correct signs: + for income, - for expenses'])
    ws.append(['- Subcategory must match exactly with Categories sheet'])
    
    ws.column_dimensions['A'].width = 50
    ws.column_dimensions['B'].width = 10
    
    # Make important text bold
    for row in [3, 4, 5, 9, 10, 12, 16]:
        ws.cell(row, 1).font = Font(bold=True)
    
    print('✓ Import Instructions sheet created')

def main():
    """Main function to create budget tracker"""
    print("\nCreating Budget Tracker v2.0...")
    print("=" * 50)
    
    wb = Workbook()
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])
    
    create_categories_sheet(wb)
    create_budget_sheet(wb)
    create_all_transaction_sheets(wb)
    create_all_transactions_sheet(wb)
    create_dashboard_sheet(wb)
    create_import_instructions_sheet(wb)
    
    wb.save('/app/Budget_Tracker.xlsx')
    print("=" * 50)
    print("\n✅ Budget_Tracker.xlsx created successfully!")
    print("\n📋 What's included:")
    print("   • Categories sheet (master list)")
    print("   • Budget sheet (monthly targets)")
    print("   • Maybank, Bigpay, Wise, Cash (transaction sheets)")
    print("   • All Transactions (combined view)")
    print("   • Dashboard (overview & metrics)")
    print("   • Import Instructions")
    print("\n🎯 Key improvements:")
    print("   ✓ Separate sheet per account (easier CSV import)")
    print("   ✓ Subcategory input only (Category auto-fills)")
    print("   ✓ +/- amounts (no Type column needed)")
    print("   ✓ Ready for dropdown validation in Google Sheets")
    print("\n📝 Next steps:")
    print("   1. Upload to Google Sheets")
    print("   2. Set up data validation dropdowns (see Import Instructions)")
    print("   3. Import your bank CSVs")
    print("   4. Start tracking!")

if __name__ == "__main__":
    main()
