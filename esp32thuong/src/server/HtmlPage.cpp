#include "HtmlPage.h"

String htmlPage()
{
    String html = R"rawliteral(
<!DOCTYPE html>
<html>
<head>
<meta charset='UTF-8'>
<title>ESP32 COLOR SORT</title>

<style>

body{
font-family:Arial;
background:#f2f2f2;
text-align:center;
padding:30px;
}

.container{
background:white;
padding:20px;
border-radius:10px;
max-width:400px;
margin:auto;
}

select{
padding:10px;
margin:10px;
width:200px;
}

button{
padding:10px 20px;
font-size:16px;
}

</style>

</head>

<body>

<div class='container'>

<h2>ESP32 COLOR SORT</h2>

<form action='/save'>

<h3>Servo 1</h3>

<select name='servo1'>

<option value='red'>
RED
</option>

<option value='green'>
GREEN
</option>

<option value='blue'>
BLUE
</option>

<option value='yellow'>
YELLOW
</option>

</select>

<h3>Servo 2</h3>

<select name='servo2'>

<option value='red'>
RED
</option>

<option value='green'>
GREEN
</option>

<option value='blue'>
BLUE
</option>

<option value='yellow'>
YELLOW
</option>

</select>

<br><br>

<button type='submit'>
SAVE
</button>

</form>

</div>

</body>

</html>
)rawliteral";

    return html;
}