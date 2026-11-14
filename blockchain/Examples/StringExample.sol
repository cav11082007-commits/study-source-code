//SPDX-License-Identifier: GPL-3.0

pragma solidity >=0.8.30 < 0.9.0;

contract StringSample {
    string public myString = "hello world";
    
    function setNewValue(string memory _myString) public {
        myString = _myString;
    
    }

}
