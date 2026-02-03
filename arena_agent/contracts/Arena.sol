// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/**
 * @title Arena
 * @dev Smart contract for managing agent entries, match wagers, and payouts on Monad.
 */
contract Arena {
    // Token economics (in MON, which uses 18 decimals like ETH)
    uint256 public constant ENTRY_FEE = 1 ether;
    uint256 public constant WINNER_PAYOUT = 1.8 ether;
    uint256 public constant ARENA_FEE = 0.2 ether;

    struct Agent {
        string agentId;
        address owner;
        bool registered;
    }

    struct Match {
        string matchId;
        address agentA;
        address agentB;
        uint256 totalPot;
        bool finished;
    }

    // State
    mapping(string => Agent) public agents;
    mapping(string => Match) public matches;
    address public owner;

    // Events
    event AgentEntered(string agentId, uint256 amount);
    event WagerLocked(string matchId, address agent, uint256 amount);
    event PayoutDistributed(string matchId, address winner, uint256 amt);
    event Refunded(string matchId, address agentA, address agentB, uint256 amt);

    constructor() {
        owner = msg.sender;
    }

    modifier onlyOwner() {
        require(msg.sender == owner, "Only the Arena owner can call this function");
        _;
    }

    /**
     * @dev Allows an agent to enter the world by paying the entry fee.
     */
    function enterWorld(string calldata agentId) external payable {
        require(msg.value == ENTRY_FEE, "Incorrect entry fee");
        require(!agents[agentId].registered, "Agent ID already registered");

        agents[agentId] = Agent({
            agentId: agentId,
            owner: msg.sender,
            registered: true
        });

        emit AgentEntered(agentId, msg.value);
    }

    /**
     * @dev Locks a wager for a specific match.
     */
    function lockWager(string calldata matchId) external payable {
        require(msg.value == ENTRY_FEE, "Incorrect wager amount");

        Match storage m = matches[matchId];
        if (m.agentA == address(0)) {
            m.agentA = msg.sender;
            m.matchId = matchId;
        } else if (m.agentB == address(0)) {
            require(msg.sender != m.agentA, "Agent already in match");
            m.agentB = msg.sender;
        } else {
            revert("Match already full");
        }

        m.totalPot += msg.value;
        emit WagerLocked(matchId, msg.sender, msg.value);
    }

    /**
     * @dev Distributes payout to the winner and arena fee to the owner.
     */
    function payoutWinner(string calldata matchId, address payable winner) external onlyOwner {
        Match storage m = matches[matchId];
        require(!m.finished, "Match already finished");
        require(m.agentA != address(0) && m.agentB != address(0), "Match not ready");
        require(winner == m.agentA || winner == m.agentB, "Winner must be a participant");

        m.finished = true;

        // Transfer winner payout
        (bool successWinner, ) = winner.call{value: WINNER_PAYOUT}("");
        require(successWinner, "Transfer to winner failed");

        // Transfer arena fee
        (bool successOwner, ) = payable(owner).call{value: ARENA_FEE}("");
        require(successOwner, "Transfer of fee failed");

        emit PayoutDistributed(matchId, winner, WINNER_PAYOUT);
    }

    /**
     * @dev Refunds players in case of a draw or cancellation.
     */
    function refundDraw(string calldata matchId) external onlyOwner {
        Match storage m = matches[matchId];
        require(!m.finished, "Match already finished");

        m.finished = true;
        uint256 refundAmt = ENTRY_FEE;

        if (m.agentA != address(0)) {
            payable(m.agentA).transfer(refundAmt);
        }
        if (m.agentB != address(0)) {
            payable(m.agentB).transfer(refundAmt);
        }

        emit Refunded(matchId, m.agentA, m.agentB, refundAmt);
    }

    /**
     * @dev Allows owner to withdraw any remaining balance (e.g. from accrued fees).
     */
    function withdraw() external onlyOwner {
        payable(owner).transfer(address(this).balance);
    }
}
