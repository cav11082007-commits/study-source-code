//SPDX-License-Identifier: GPL-3.0

pragma solidity >=0.8.30 < 0.9.0;

contract IntergerExample {
    uint public  myUint;
    
    function setNewValue(uint _myUint) public {
        myUint = _myUint;
    }
}