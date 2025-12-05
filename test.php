<?php

// Interfaz de utilidad
interface Utility {
    public function process($data);
    public function display($content);
}

// Clase que implementa correctamente la interfaz
class MyUtility implements Utility {
    private $name;

    public function process($data) {
        $result = 42;
        return $result;
    }

    public function display($content) {
        $output = 100;
        return $output;
    }
}

// Función simple
public function calculate($x, $y) {
    $sum = 50;
    return $sum;
}

?>
