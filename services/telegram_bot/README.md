# Telegram Bot Structure

## Overview

The Telegram bot has been refactored from a monolithic structure to a modular, maintainable architecture.

## File Structure

```
services/telegram_bot/
├── bot.py                 # Main bot class
├── states.py             # FSM states
├── keyboards.py          # Keyboard layouts
├── utils.py              # Utility functions
├── filters.py            # Custom filters
├── handlers/             # Handler modules
│   ├── __init__.py
│   ├── commands.py       # Command handlers
│   ├── callbacks.py      # Callback handlers
│   └── messages.py       # Message handlers
└── README.md            # This file
```

## Components

### 1. Main Bot Class (`bot.py`)

The main `SMMBot` class that:
- Initializes all services and handlers
- Registers handlers with the dispatcher
- Manages bot lifecycle (start/stop)

### 2. States (`states.py`)

Defines all FSM (Finite State Machine) states for user interactions:
- `waiting_for_knowledge_file`
- `waiting_for_post_date`
- `waiting_for_post_theme`
- etc.

### 3. Keyboards (`keyboards.py`)

Contains all keyboard layout functions:
- `create_main_menu()` - Main menu keyboard
- `create_knowledge_base_keyboard()` - Knowledge base options
- `create_welcome_keyboard()` - Welcome message keyboard
- `create_profile_keyboard()` - Profile options

### 4. Utils (`utils.py`)

Utility functions for:
- HTML to Markdown conversion
- Message editing/sending
- Text formatting
- User profile formatting

### 5. Filters (`filters.py`)

Custom filters for message handling:
- `TextFilter` - Exact text matching

### 6. Handlers

#### Commands (`handlers/commands.py`)
Handles all bot commands:
- `/start` - Welcome message
- Profile command
- Knowledge base command
- Social networks command
- Posts command
- Planning command

#### Callbacks (`handlers/callbacks.py`)
Handles all callback queries:
- Trial activation
- Subscription payment
- Knowledge base operations
- Safe mode toggle
- Navigation callbacks

#### Messages (`handlers/messages.py`)
Handles text messages and documents:
- Document uploads
- Text input for knowledge base
- General message handling

## Benefits of New Structure

### 1. **Modularity**
- Each component has a single responsibility
- Easy to locate and modify specific functionality
- Clear separation of concerns

### 2. **Maintainability**
- Smaller, focused files
- Easier to debug and test
- Better code organization

### 3. **Scalability**
- Easy to add new handlers
- Simple to extend functionality
- Clean architecture for team development

### 4. **Testability**
- Individual components can be tested separately
- Mock dependencies easily
- Better test coverage

## Usage

### Adding New Commands

1. Add command handler in `handlers/commands.py`:
```python
async def cmd_new_command(self, message: types.Message):
    """Handle new command"""
    await message.answer("New command response")
```

2. Register handler in `bot.py`:
```python
self.dp.message.register(self.command_handlers.cmd_new_command, Command("new_command"))
```

### Adding New Callbacks

1. Add callback handler in `handlers/callbacks.py`:
```python
async def cb_new_callback(self, callback: types.CallbackQuery):
    """Handle new callback"""
    await callback.answer("Callback response")
```

2. Register handler in `bot.py`:
```python
self.dp.callback_query.register(self.callback_handlers.cb_new_callback, lambda c: c.data == "new_callback")
```

### Adding New Keyboards

1. Add keyboard function in `keyboards.py`:
```python
def create_new_keyboard() -> InlineKeyboardMarkup:
    """Create new keyboard"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Button", callback_data="callback")]
    ])
```

2. Use in handlers:
```python
keyboard = create_new_keyboard()
await message.answer("Text", reply_markup=keyboard)
```

## Migration from Old Structure

The old monolithic `bot.py` has been renamed to `bot_old.py` for reference. All functionality has been preserved and improved:

- ✅ All commands work the same
- ✅ All callbacks work the same
- ✅ All keyboards work the same
- ✅ Better error handling
- ✅ Cleaner code structure
- ✅ Easier to maintain and extend

## Best Practices

1. **Keep handlers focused** - Each handler should have a single responsibility
2. **Use descriptive names** - Function and variable names should be clear
3. **Handle errors gracefully** - Always include try-catch blocks
4. **Document functions** - Add docstrings to all public methods
5. **Follow naming conventions** - Use consistent naming patterns
6. **Test thoroughly** - Test each component individually

This modular structure makes the bot much more professional and maintainable for production use.
