// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract PhishRegistry {

    mapping(string => bool) private knownHashes;
    event HashStored(string hash);

    function storeHash(string memory _hash) public {
        knownHashes[_hash] = true;
        emit HashStored(_hash);
    }

    function isPhishing(string memory _hash) public view returns (bool) {
        return knownHashes[_hash];
    }
}
