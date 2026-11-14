//SPDX-License-Identifier: GPL-3.0

pragma solidity >=0.8.30 < 0.9.0;

contract BooleanSample {
    bool public  myBool;
    
    function setNewValue(bool _myBool) public {
        myBool = _myBool;
    
    }
    function negatebool() public {
        myBool = !myBool;
    }
    function retrieve() public view returns (bool){
        return myBool;
    }
}