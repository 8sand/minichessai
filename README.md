# ♟️ Mini Chess AI Engine

A reduced-scale chess engine built in Python featuring human and AI gameplay, with support for **Minimax** and **Alpha-Beta pruning**.

This project simulates a simplified chess environment on a smaller board, making it ideal for experimenting with **search algorithms**, **game logic**, and **AI decision-making**.

---

## 🚀 Features

- Multiple game modes:
  - Human vs Human  
  - Human vs AI  
  - AI vs AI  
- AI powered by:
  - Minimax algorithm  
  - Alpha-Beta pruning (optimized search)  
- Interactive GUI with drag-and-drop pieces  
- CLI interface synchronized with GUI  
- Automatic game logging (move-by-move trace files)  
- Valid move highlighting in GUI  

---

## 🧠 Game Overview

This is a simplified version of chess played on a **5x5 board** with a reduced set of pieces:

- King  
- Queen  
- Bishop  
- Knight  
- 2 Pawns  

**Rules:**
- White moves first  
- Game ends when:
  - A King is captured (win)
  - No captures in 10 turns (draw)
  - 100 turns reached (draw)

---

## 🛠️ Tech Stack

- Python  
- Object-Oriented Programming (OOP)  
- Game tree search algorithms  
- Multithreading (for GUI + CLI synchronization)

---

## ⚙️ Installation & Setup

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd <your-repo-name>