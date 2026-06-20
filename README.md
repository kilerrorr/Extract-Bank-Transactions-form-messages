Prerequisites:
- An iOS device (with the shortcuts app) updated to the latest software version.
  
- Computer running on the same Wi-Fi network as the device.
  
- Any Python IDE

Step 1 
- Install the attached file and edit line 18 in the code.
  
- You need to install one library and the rest are included into Python's library.
  
- To install this library use this command: "!PIP install Flask". In your IDE's terminal.

Step 2
- Edit line 18 in the code to the folder you want the csv file to be placed in. Pro tip do not remove the r in the beginning it tells Python to read the slashes correctly.
- 
- In line 58 is a list of trigger words to know if this amount is to be credited, So if your message contain other keywords include them so the code works with you.
- 
- In line 60 same thing with line 58 difference is that it is for Debited amount.

This is a link to the shortcut. Change the "computahipaddress" to your compuer's IP address and set the number of items to the number of transacions you want.

But in any case the link does not work do step 3.

"https://www.icloud.com/shortcuts/8b5b07ae61b14c3293013c7e941130ee"

Step 3
- To automatically push the amounts in the csv file must do the following on the iOS device.
  
-1- Open the shortcuts app -> press the + sign in the top right corner -> search for Find Message and select it.
  
-2- Press on the isRead selection button -> select Body -> select the common string that is in every text that is from the bank (typically last 4 digits of bank card).

-3- Set order to latest first () -> Sort by make it by Date -> Enable Limit -> the number of items is the number of transactions (1 transaction = 1 item).

-4- Search for Repeat with Each -> search for Get Contents of URL and place in between the Repeat with Each if not done automatically.

-5- Inside the Get contents remove the variable that is in blue and insert this "http://[YOUR_LAPTOP_IP]:5000/transaction" -> set the Method to POST.

-6- Open the Headers and add a new header -> in the Key write "Content-Type" and in the Text "application/json" -> Request Body set JSON.

-7- Add new field of type Text -> in the Key write "message" and Value set to "Repeat Item".

-8- Add new field of type Text -> in the Key write "Date" and Value set to "Date".

Step 4
- Run the code before running the shortcut on your phone.
- Enjoy!

