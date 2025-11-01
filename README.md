# Tower Defense Game - Python Version

A fully functional tower defense game converted from JavaScript to Python using Pygame.

## Features

- **5 Difficulty Levels**: Easy, Medium, Hard, Insane, Impossible
- **Complete Crate System**: Basic and Advanced crates with different rarities
- **20+ Plant Towers**: Each with unique abilities (AOE, income generation, etc.)
- **Wave-based Gameplay**: Progressive difficulty with boss enemies every 10 waves
- **Inventory Management**: Collect plants and select your loadout
- **Godly Plant Notifications**: Get notified when you find rare plants!

## Installation

1. Install Python 3.7 or higher
2. Install Pygame:
   ```bash
   pip install pygame
   ```
   Or install from requirements:
   ```bash
   pip install -r requirements.txt
   ```

## How to Play

1. Run the game:
   ```bash
   python main.py
   ```

2. **Collect Plants**: Use Basic and Advanced crates to collect plant towers
3. **Build Inventory**: Go to Inventory and select exactly 5 plants for your loadout
4. **Start Game**: Choose a difficulty and begin playing
5. **Place Towers**: Click on tower buttons in the sidebar, then click on the map to place
6. **Start Waves**: Click "Start Wave" to begin each wave
7. **Manage Resources**: Earn money by defeating enemies and use it to place more towers

## Controls

- **Left Click**: Place towers, interact with UI
- **Right Click**: Sell towers (50% refund)
- **Escape**: Cancel tower placement or return to menu

## Tower Types

### Basic Crate Plants
- **Tomato**: Basic damage tower
- **Cactus**: Fast-firing tower
- **Bamboo**: AOE damage tower
- **Money Tree**: Generates income over time
- **Carrot**: Very fast but low damage
- **Blueberry**: High damage single target
- **Watermelon**: Ultra-fast firing
- **Sunflower**: Extreme damage single target
- **Lazer Plant**: Rapid-fire tower
- **Bloodvine**: High damage with good range (Godly rarity)

### Advanced Crate Plants
- **Pomegranate**: Strong basic tower
- **Rose Trap**: Single-use high damage trap
- **Pumpkin**: Heavy damage tower
- **Venus Fly Trap**: Multi-use trap with short range
- **Durian**: AOE damage tower
- **Daisy**: Damage amplification tower
- **Potshade**: Slowing tower
- **Garden Mirror**: Mimic other towers
- **Lucky Clover**: Luck enhancement (Godly rarity)
- **Beehive**: Summons bees for map-wide coverage (Godly rarity)

## Rarity System

- **Common** (Gray): Basic plants, easy to find
- **Uncommon** (Green): Useful plants with special abilities  
- **Rare** (Blue): Powerful plants with unique mechanics
- **Epic** (Red): Very strong plants with high impact
- **Godly** (Pink): Extremely rare plants with game-changing abilities

## Tips

- Start with Basic crates to build up your initial collection
- Advanced crates have better plants but are harder to obtain
- Income towers (Money Tree) are essential for long-term success
- AOE towers are great for dealing with large waves
- Plan your 5-plant loadout carefully - you can't change it mid-game
- Right-click towers to sell them for 50% of their cost if you need to relocate

## Differences from Original

This Python version maintains all the core gameplay while offering:
- Better performance for complex calculations
- Cleaner code structure for easier modification
- Native desktop application (no browser required)
- Potential for easier expansion and modding

Enjoy defending your garden!
