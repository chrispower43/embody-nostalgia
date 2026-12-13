<?php

ini_set('display_errors', 1);
ini_set('display_startup_errors', 1);
error_reporting(E_ALL);

error_log("Incoming POST to getit.php:\n" . print_r($_POST, true));

// TODO: adding secret key for increased security

$xt = $_POST['arrX'] ?? null;
$yt = $_POST['arrY'] ?? null;
$t = $_POST['arrTime'] ?? null;
$xtd = $_POST['arrXD'] ?? null;
$ytd = $_POST['arrYD'] ?? null;
$td = $_POST['arrTimeD'] ?? null;
$mdt = $_POST['arrMD'] ?? null;
$mut = $_POST['arrMU'] ?? null;
$file = $_POST['file'] ?? null;

// input verification if someone wants
if(!isset($xt) || !isset($yt) || !isset($t) || !isset($mdt) || !isset($mut)){
        error_log("ERROR: Missing one or more required POST variables.");
         
        $required_vars = ['arrX', 'arrY', 'arrTime', 'arrXD', 'arrYD', 'arrTimeD', 'arrMD', 'arrMU', 'file'];
        $missing = [];

        foreach ($required_vars as $var) {
            if (!isset($_POST[$var])) {
                $missing[] = $var;
            }
        }

        if (!empty($missing)) {
            error_log("ERROR: Missing required POST variables: " . implode(', ', $missing));
            echo "ERROR: Missing required variables: " . implode(', ', $missing);
            exit;
        }
        echo "ERROR: some variables are missing\n";
        exit;
}

// let's build the text based on what we have

$mytext="";
if(!empty($xt))
{

	for($c=0;$c<count($xt);$c++){
 	   $mytext.=$t[$c].",".$xt[$c].",".$yt[$c]."\n";
	}
}
// add a separator
$mytext.="-1,-1,-1\n";

// add the drawing data
if(!empty($xtd))
{	for($c=0;$c<count($xtd);$c++){
	    $mytext.=$td[$c].",".$xtd[$c].",".$ytd[$c]."\n";
	}
}
// add a separator
$mytext.="-1,-1,-1\n";

if(!empty($mdt))
{
	for($c=0;$c<count($mdt);$c++){
    	$mytext.=$mdt[$c].",,\n";
	}
}

// add a separator
$mytext.="-1,-1,-1\n";

if(!empty($mut))
{
	for($c=0;$c<count($mut);$c++){
        $mytext.=$mut[$c].",,\n";
	}
}   

$arr=explode('/',$file);     //0 is the ., 1 is subjects, 2 is subject id, 3 is the presentation file
$subject=$arr[2];
$fh = fopen($file, 'w') or die("2");
fwrite($fh, $mytext);
fclose($fh);

// Rename the file based on presentation rules
$presentation = $arr[3]; // should be like "01.csv", "23.csv", etc.
$presentationNumber = pathinfo($presentation, PATHINFO_FILENAME); // "01", "23", etc.

if (in_array($presentationNumber, ['01', '02', '03', '04'])) {
    $newFileName = $subject . "-Nost" . $presentationNumber . ".csv";
} else if(in_array($presentationNumber, ['10', '20', '30', '40'])) {
    $newFileName = $subject . "-Cont" . $presentationNumber . ".csv";
} else {
    $newFileName = $subject . "-Cont" . $presentationNumber . ".csv";
}

$newFilePath = "./subjects/$subject/$newFileName";

// Try renaming
if (!rename($file, $newFilePath)) {
    error_log("ERROR: Could not rename file $file to $newFilePath");
}
echo "1";

