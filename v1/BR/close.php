<?php
include_once('settings.php');
include_once('lib.php');
include('header.php');

?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" type="text/css" href="styles.css">
    <style>
        #container {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            font-size: 20px;
            padding: 20px;
            height: 400px;
        }
        h2 {
            font-size: 24px;
        }
        b {
            font-size: 22px;
        }
        .error {
            color: red;
            font-size: 18px;
            font-weight: bold;
            margin-top: 20px;
        }
        #close-link {
            color: #093;
            font-weight: bold;
            text-decoration: none;
            cursor: pointer;
        }
        #close-link:hover {
            background: #093;
            color: #fff;
            padding: 5px;
            border-radius: 5px;
        }
    </style>
    <script>
        </script>
</head>
<body>
    <div id="header" style="text-align:center; padding:15px; font-size:22px;">
        <h1>A Fechar a Página</h1>
    </div>
 
    <div id="container">
    <h2>Obrigado pela sua submissão!</h2>
    <p>Pode agora fechar este separador e voltar para a questionário</p>
    </div>
    <div id="footer" style="text-align:center; padding:15px; font-size:18px;"></div>
</body>
</html>

