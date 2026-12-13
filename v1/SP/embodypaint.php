<?php
    include_once('settings.php');
    include_once('lib.php');
    include_once('headerpaint.php');
        
    if (!isset($_GET['userID']) || !isset($_GET['presentation'])) {
    header("Location: error.html"); // Replace with your actual error page if needed
    exit();
    }
    
    $stimuli=loadTxt($stimulusfile,0);
    
    $userID=$_GET['userID'];
    $subject = $_GET['userID'];
    
        //$p=$_GET['presentation'];
    $obfuscated = $_GET['presentation'];
    $presentation = intval($obfuscated) / 371299;
    $presentationNumber = pathinfo($presentation, PATHINFO_FILENAME); // "01", "10", etc.
        
    // Check if this is an example round (presentation = 0)
    $isExampleRound = ($presentation == 0);

    $p = str_pad($presentation, 2, "0", STR_PAD_LEFT);
    //middle part of the image
    if (!$isExampleRound) {
        // Only set up file paths and checks if this is not an example round
        $outfile="./subjects/$userID/$p.csv";

        // Construct expected file name based on rules
        if (in_array($presentationNumber, ['01', '02', '03', '04'])) {
            $expectedFile = $subject . "-Nost" . $p . ".csv";
        } else if (in_array($presentationNumber, ['10', '20', '30', '40'])) {
            $expectedFile = $subject . "-Cont" . $p . ".csv";
        } else {
            $expectedFile = $subject . "-Cont" . $p . ".csv";
        }

        $expectedPath = "./subjects/$subject/$expectedFile";

        // Check if the file already exists (i.e., already submitted)
        if (file_exists($expectedPath) && $userID!=1) {
            header("Location: close.php");
            exit();
        }
    } else {
        // For example rounds, use a dummy outfile path
        $outfile = "/dev/null";
    }    
     
    $date = date('Y-m-d');
    $time = date('H:i:s');
    $browser = $_SERVER['HTTP_USER_AGENT'];
    $ip = $_SERVER['REMOTE_ADDR'] ?? 'UNKNOWN';

    $logMessage = "PAINT: [$time] userID=$userID | IP=$ip | presentation=$presentation | browser=$browser\n";

    $logDir = __DIR__ . '/devlog';
    $logFile = "$logDir/devlog-$date.txt";

    // Ensure directory exists
    if (!is_dir($logDir)) {
        mkdir($logDir, 0755, true);
    }

    // Append to today's devlog
    file_put_contents($logFile, $logMessage, FILE_APPEND);
    
     
    // Only log dev access if userID is 1
    if ($userID == 1) {
       // Also print dev mode banner
        echo '<div style="color:red; font-weight:bold; text-align:center; padding:15px; background-color:#ffe6e6; border:2px solid red;">';
        echo 'WARNING: DEV MODE — Data will NOT be saved.<br>';
        echo "Presentation #: <code>$presentation</code><br>";
        echo "Date: <code>$date</code> — Time: <code>$time</code><br>";
        echo "Browser: <code>$browser</code>";
        echo '</div>';
    } elseif ($isExampleRound) {
        echo '<div style="color:blue; font-weight:bold; text-align:center; padding:15px; background-color:#e6f3ff; border:2px solid blue;">';
        echo 'FASE DE PRÁCTICA — Los datos no se registrarán.<br>';
        echo '</div>';
    }



    if (!is_numeric($presentation) || $presentation != floor($presentation)) {
        header("Location: error.html");
        exit;
    }
  
?>


<div id ="header">
</div>


</div>

<div id="container">

<div style="bottom:0px;left:0px;">
<span></span><span>&nbsp;</span>
</div>

<!---instructions in the middle-->
<div style="text-align:center;margin-top:50px;">
<div id = "pboxL"><h3 style="font-weight:bold;"><br>
<?php echo $tasklabel;?></h3> </div>
        
    <div style="margin-top:10px;color:#666;font-style:italic;">
    Si el cursor deja de pintar,</br> haga clic en el botón de restablecer situado en la parte inferior izquierda.    </div>

<?php if($type == 'paintimages'){
    if(file_exists($stimuli[$p])):
        $stimulusimage = $stimuli[$p];
    else:
        $stimulusimage = './yuno.jpg';
    endif;
    ?>
<img style="width:480px;margin-top:10px;border:2px solid black;" src="<?php echo $stimulusimage;?>">
</div>
<?php }elseif($type == 'paintwords'){?>
</div>
<?php }?>

<div id="pbox">
    <div id="pbox1">
    </div>
    <div id="pbox1L">
<?php echo $labels[0]; ?>
    </div>

    <div id="pbox2">
    </div>
    <div id="pbox2L">
<?php echo $labels[1]; ?>
    </div>
    </div>

<!--- navigation -->

</div>

<script type="text/javascript">
        var temp=document.getElementById("pbox");
        temp.onselectstart = function() { this.style.cursor='crosshair'; return false; }
</script>


<div id = "footer">

<form method="POST" action="getit.php" id="movenext">
<div style="float:right;margin-right:10px;margin-top:10px;">
<input type="submit" value="<?php echo $pagetexts['forward'];?>" style="color:#093;cursor:pointer;background:#ddd;font-size:20px;padding:1px;font-weight:bold;"></div></form>

<form action="#"><input type="button" style="color:#f00;cursor:pointer;background:#ddd;font-size:20px;padding:1px;font-weight:bold;margin-top:10px;margin-left:10px;" value=<?php echo $pagetexts['delete'];?>  onClick="history.go()"></form>

<script type="text/javascript" >

window.addEventListener("pageshow", function(event) {
    if (event.persisted) {
        // Redirect to another page when user navigates back
        window.location.href = "close.php";
    }
});


// $("span:first").text('ac '+spraycan);
var outfile="<?php echo $outfile; ?>";
var xp=$("#pbox").offset().left;
var yp=$("#pbox").offset().top;
var arrX = new Array(0);
var arrY = new Array(0);
var arrTime = new Array(0);

var arrXD = new Array(0);
var arrYD = new Array(0);
var arrTimeD = new Array(0);

var arrMD = new Array(0);
var arrMU = new Array(0);

spraycan();
$("#pbox").mousemove(function(e){
                     var x= e.pageX - xp;
                     var y = e.pageY - yp;
                     var colid=Math.floor((x/10)%10);
                     if(x<450)
                     spraycan.currColour = 'ff0000';
                     else
                     spraycan.currColour = '0000ff';
                     
                     arrX.push(x);
                     arrY.push(y);
                     arrTime.push(e.timeStamp);
                     
                     // debug stuff
                     /*                     
                      var pageCoords = "( " + arrXD[arrXD.length-1] + ", " + x + " )";
                      $("span:first").text("( xD, x ) - " + pageCoords);
                      $("span:last").text("( e.timeStamp ) - " + e.timeStamp);
                      */

                     //}).mousedown(function(e){
                     //  arrMD.push(e.timeStamp);
                     
                     //}).mouseup(function(e){
                     //  arrMU.push(e.timeStamp);
                     
                     });

    /* attach a submit handler to the form */
    $("#movenext").submit(function(event) {
        /* stop form from submitting normally */
        event.preventDefault();
        
        <?php if ($isExampleRound): ?>
            // For example rounds, just redirect to the next page without saving
            window.location = "close.php";
        <?php else: ?>
            // Normal round - proceed with data saving
            console.log("arrX:", arrX);
            console.log("arrY:", arrY);
            console.log("arrTime:", arrTime);
            console.log("arrXD:", arrXD);
            console.log("arrYD:", arrYD);
            console.log("arrTimeD:", arrTimeD);
            console.log("arrMD:", arrMD);
            console.log("arrMU:", arrMU);
            console.log("file:", outfile);

            /* get some values from elements on the page: */
            var $form = $( this );
            url = $form.attr( 'action' );

            /* Send the data using post and put the results in a div */
            $.post( url, {'arrX': arrX, 'arrY': arrY, 'arrTime': arrTime,'arrXD': arrXD, 'arrYD': arrYD, 'arrTimeD': arrTimeD, 'arrMU': arrMU, 'arrMD': arrMD, 'file': outfile },
                function(data) {
                    if(data==1){
                        window.location = "close.php";
                    }
                    else{
                        alert("Submission failed. Please try again.");
                        // Optionally reload the page to reset things
                        window.location.reload();
                    }
                }
            );
        <?php endif; ?>
    });
</script>

<?php
    include('footer.php');
?>
