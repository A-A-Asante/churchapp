<?php
$db = mysqli_connect('localhost','root','','form');
if(isset($_POST['save'])){
    $fname = $_POST['fname'];
    $surname = $_POST['surname'];
    $dob = $_POST['dob'];

    $query = "INSERT INTO form_tb(fname,surname,dob)
                VALUES('$fname','$surname','$dob')";

    mysqli_query($db,$query);
}
$result = mysqli_query($db,'SELECT * FROM form_tb');
?>

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Document</title>
</head>
<body>
    <form action="form.php" method="POST">
        <label for="">Name</label>
        <input type="text" name="fname" id="">

        <label for="">Surname</label>
        <input type="text" name="surname" id="">

        <label for="">Date Of Birth</label>
        <input type="date" name="dob" id="">

        <button name='save' value="Save"></button>
    </form>

    
        <table>
            <tr>
                <th>Name</th>
                <th>DOB</th>
                <th>Action</th>
            </tr>
        <?php
    while($row = mysqli_fetch_array($result)){
        ?>
            <tr>
        
                <td><?php echo $row['fname'].' '.$row['surname']; ?></td>
                <td><?php echo $row['dob']; ?></td>
                <td></td>
            
            </tr>
        <?php } ?> 
   </table>
</body>
</html>