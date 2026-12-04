import asyncio
import dolphin_memory_engine as dme
from typing import TYPE_CHECKING
from CommonClient import CommonContext, get_base_parser, gui_enabled, server_loop, ClientCommandProcessor, logger
from Utils import async_start
from worlds.LauncherComponents import launch

from .locations import (
    LOCATION_NAME_TO_ID,
    accurateDoorLocations as doorLocations,
    accurateChestLocations as chestLocations
)
from .items import allItems, chestItems, doorItems

if TYPE_CHECKING:
    import kvui
diskOrder = [
    'Quilty Square Soundtrack', 'Grass Land Soundtrack', 'Hot Land Soundtrack', 'Treat Land Soundtrack', 'Water Land Soundtrack', 'Snow Land Soundtrack', 'Space Land Soundtrack', 'Dream Land Soundtrack',
    'Quilty Court Soundtrack', 'Patch Castle Soundtrack',
    'Fountain Gardens Soundtrack', 'Flower Fields Soundtrack', 'Rainbow Falls Soundtrack', 'Big-Bean Vine Soundtrack', 'Mole Hole Soundtrack', 'Weird Woods Soundtrack',
    'Pyramid Sands Soundtrack', 'Lava Landing Soundtrack', 'Cool Cave Soundtrack', 'Dino Jungle Soundtrack', 'Dusk Dunes Soundtrack',
    'Toy Tracks Soundtrack', 'Mushroom Run Soundtrack', 'Melody Town Soundtrack', 'Dark Manor Soundtrack',
    'Splash Beach Soundtrack', 'Secret Island Soundtrack', 'Blub-Blub Ocean Soundtrack', 'Deep-Dive Deep Soundtrack',
    'Snowy Fields Soundtrack', 'Cozy Cabin Soundtrack', 'Mt. Slide Soundtrack', 'Frosty Wheel Soundtrack',
    'Future City Soundtrack', 'Tube Town Soundtrack', 'Stellar Way Soundtrack', 'Tankbot Soundtrack', 'Outer Rings Soundtrack',
    'Green Greens', 'Butter Building', 'Bubbly Clouds', 'Gourment Race', 'Ice Cream Island', 'Halberd',
    'Fangora Soundtrack', 'Hot Wings Soundtrack', 'Squashini Soundtrack', 'Capamari Soundtrack', 'King Dedede Soundtrack', 'Meta Knight Soundtrack', 'Yin-Yarn Soundtrack',
    'Staff Credits Soundtrack'
]

class KirbyYarnCommandProcessor(ClientCommandProcessor):
    def __init__(self, ctx: CommonContext):
        super().__init__(ctx)

    def _cmd_dolphin(self) -> None:
        """
        Check if Dolphin is connected
        """
        if self.ctx.isDolphinConnected:
            self.output("Dolphin is connected.")
        else:
            self.output("Dolphin is not connected.")

    def _cmd_setup(self):
        """
        Setup file 1 for Archipelago use.
        For the best results file 1 MUST be empty
        """
        if self.ctx.isDolphinConnected:
            self.ctx.scheduleSetup = True
        else:
            self.output("Dolphin not connected.\nUnable to run setup.")

    def _cmd_update(self):
        """
        Sync status with the AP world
        """
        if self.ctx.isFileOneLoaded:
            self.ctx.scheduleSendItems = True
            self.ctx.scheduleReceiveItems = True
        else:
            self.output("Please load file 1 before running this command.")

class KirbyYarnContext(CommonContext):
    game = "Kirby's Epic Yarn"
    items_handling = 0b111
    command_processor = KirbyYarnCommandProcessor

    isDolphinConnected = False
    isFileOneLoaded = False
    scheduleSetup = False
    scheduleReceiveItems = False
    scheduleSendItems = False

    stateRadioButton = "inLevel"

    unlock_castle = False
    unlock_fangora = False
    unlock_hotwings = False
    unlock_squashini = False
    unlock_capamari = False
    unlock_kingdedede = False
    unlock_metaknight = False


    async def server_auth(self, password_requested: bool = False):
        if password_requested and not self.password:
            await super(KirbyYarnContext, self).server_auth(password_requested)
        await self.get_username()
        await self.send_connect(game="Kirby's Epic Yarn")

    def on_package(self, cmd: str, args: dict):
        if cmd == "Connected":
            self.game = self.slot_info[self.slot].game
            async_start( self.send_msgs([{"cmd": "Set", "key": (str(self.username) + "_unlock_castle"), "default": False, "operations": []}]))
            async_start( self.send_msgs([{"cmd": "Set", "key": (str(self.username) + "_unlock_fangora"), "default": False, "operations": []}]))
            async_start( self.send_msgs([{"cmd": "Set", "key": (str(self.username) + "_unlock_hotwings"), "default": False, "operations": []}]))
            async_start( self.send_msgs([{"cmd": "Set", "key": (str(self.username) + "_unlock_squashini"), "default": False, "operations": []}]))
            async_start( self.send_msgs([{"cmd": "Set", "key": (str(self.username) + "_unlock_capamari"), "default": False, "operations": []}]))
            async_start( self.send_msgs([{"cmd": "Set", "key": (str(self.username) + "_unlock_kingdedede"), "default": False, "operations": []}]))
            async_start( self.send_msgs([{"cmd": "Set", "key": (str(self.username) + "_unlock_metaknight"), "default": False, "operations": []}]))

            async_start(self.send_msgs([{"cmd": "Get", "keys": [
                (str(self.username) + "_unlock_castle"),
                (str(self.username) + "_unlock_fangora"),
                (str(self.username) + "_unlock_hotwings"),
                (str(self.username) + "_unlock_squashini"),
                (str(self.username) + "_unlock_capamari"),
                (str(self.username) + "_unlock_kingdedede"),
                (str(self.username) + "_unlock_metaknight")
            ]}]))

        if cmd == "Retrieved":
            if (str(self.username) + "_unlock_castle") in args["keys"]:
                self.unlock_castle = args["keys"][str(self.username) + "_unlock_castle"]
            if (str(self.username) + "_unlock_fangora") in args["keys"]:
                self.unlock_fangora = args["keys"][str(self.username) + "_unlock_fangora"]
            if (str(self.username) + "_unlock_hotwings") in args["keys"]:
                self.unlock_hotwings = args["keys"][str(self.username) + "_unlock_hotwings"]
            if (str(self.username) + "_unlock_squashini") in args["keys"]:
                self.unlock_squashini = args["keys"][str(self.username) + "_unlock_squashini"]
            if (str(self.username) + "_unlock_capamari") in args["keys"]:
                self.unlock_capamari = args["keys"][str(self.username) + "_unlock_capamari"]
            if (str(self.username) + "_unlock_kingdedede") in args["keys"]:
                self.unlock_kingdedede = args["keys"][str(self.username) + "_unlock_kingdedede"]
            if (str(self.username) + "_unlock_metaknight") in args["keys"]:
                self.unlock_metaknight = args["keys"][str(self.username) + "_unlock_metaknight"]

    async def disconnect(self, allow_autoreconnect: bool = False):
        self.game = "Kirby's Epic Yarn"
        await super().disconnect(allow_autoreconnect)

    def make_gui(self) -> type["kvui.GameManager"]:
        ui = super().make_gui()
        ui.base_title = "Kirby's Epic Yarn Client for Archipelago"
        return ui


async def dolphin_loop(ctx: KirbyYarnContext):
    def un_hook_op():
        ### 'op' stands for 'operation'
        ctx.isFileOneLoaded = False
        ctx.isDolphinConnected = False
        ctx.scheduleReceiveItems = False
        ctx.scheduleSendItems = False
        ctx.stateRadioButton = "inLevel"
        dme.un_hook()

    def file_setup_task():
        logger.info("Running setup.")
        # Unlock Badges
        hops = 0
        offset = 12
        while hops <= 40:
            level = 0x906A8F77 + (hops * offset)
            dme.write_byte(level, 0x03)
            hops += 1

        # Watch Cutscenes
        # (Also known as 'Flicks')
        ### Even though we unlock every cutscene
        ### the game will always play the cutscene if
        ### you entered the level with a door status of 0x02
        dme.write_byte(0x906A962B, 0x03)
        dme.write_byte(0x906A9637, 0x03)
        dme.write_byte(0x906A9643, 0x03)
        dme.write_byte(0x906A964F, 0x03)
        dme.write_byte(0x906A965B, 0x03)
        dme.write_byte(0x906A9667, 0x03)
        dme.write_byte(0x906A9673, 0x03)
        dme.write_byte(0x906A967F, 0x03)
        dme.write_byte(0x906A968B, 0x03)

        # Dialogs
        dme.write_byte(0x906A96F7, 0x03)
        dme.write_byte(0x906A973F, 0x03)
        dme.write_byte(0x906A971B, 0x03)
        dme.write_byte(0x906A96EB, 0x03)

        # Unlock Map (0x10) Unlock Magic Sock (0x14) Unlock shop doors (0xFF)
        dme.write_byte(0x906A7007, 0xFF)

        # Give apartment an owner
        # (To unlock only Kirby's pad do x00 x82)
        # (For everything to xFF xFF)
        # IMPORTANT: Does not open apartment doors
        dme.write_bytes(0x906A7005, b"\x00\x82")

        # Unlock shops
        dme.write_byte(0x906A7002, 0x01)  # Show merchants

        # Unlock all boss doors + patch castle
        dme.write_byte(0x906A7067 + (0 * 36), 0x03)
        dme.write_byte(0x906A7067 + (43 * 36), 0x03)
        dme.write_byte(0x906A7067 + (44 * 36), 0x03)
        dme.write_byte(0x906A7067 + (45 * 36), 0x03)
        dme.write_byte(0x906A7067 + (46 * 36), 0x03)
        dme.write_byte(0x906A7067 + (47 * 36), 0x03)
        dme.write_byte(0x906A7067 + (48 * 36), 0x03)

        # Don't run setup again this session
        ctx.scheduleSetup = False
        logger.info("Setup complete! You may now load file 1.")

    def receive_items():
        relock_first_levels()
        treasures_reset()
        # Get received item names
        for itemInt in ctx.items_received:
            item_dict = itemInt._asdict()
            item_name = allItems[item_dict["item"] - 2]
            if item_name in doorItems:
                level_offset = 36
                unlock_hops = 0

                for item in doorItems:
                    if item_name == item:
                        # These other doors will be redirected correctly when unlocked
                        if item == 'Patch Castle' and ctx.unlock_castle == False:
                            # save data to AP server
                            async_start(ctx.send_msgs(
                                [{"cmd": "Set",
                                 "key": (str(ctx.username) + "_unlock_castle"),
                                 "operations": [{"operation": "replace", "value": True}]
                                 }]))
                            ctx.unlock_castle = True
                        elif item == 'Fangora' and ctx.unlock_fangora == False:
                            async_start(ctx.send_msgs(
                                [{"cmd": "Set",
                                  "key": (str(ctx.username) + "_unlock_fangora"),
                                  "operations": [{"operation": "replace", "value": True}]
                                  }]))
                            ctx.unlock_fangora = True
                        elif item == 'Hot Wings' and ctx.unlock_hotwings == False:
                            async_start(ctx.send_msgs(
                                [{"cmd": "Set",
                                  "key": (str(ctx.username) + "_unlock_hotwings"),
                                  "operations": [{"operation": "replace", "value": True}]
                                  }]))
                            ctx.unlock_hotwings = True
                        elif item == 'Squashini' and ctx.unlock_squashini == False:
                            async_start(ctx.send_msgs(
                                [{"cmd": "Set",
                                  "key": (str(ctx.username) + "_unlock_squashini"),
                                  "operations": [{"operation": "replace", "value": True}]
                                  }]))
                            ctx.unlock_squashini = True
                        elif item == 'Capamari' and ctx.unlock_capamari == False:
                            async_start(ctx.send_msgs(
                                [{"cmd": "Set",
                                  "key": (str(ctx.username) + "_unlock_capamari"),
                                  "operations": [{"operation": "replace", "value": True}]
                                  }]))
                            ctx.unlock_capamari = True
                        elif item == 'King Dedede' and ctx.unlock_kingdedede == False:
                            async_start(ctx.send_msgs(
                                [{"cmd": "Set",
                                  "key": (str(ctx.username) + "_unlock_kingdedede"),
                                  "operations": [{"operation": "replace", "value": True}]
                                  }]))
                            ctx.unlock_kingdedede = True
                        elif item == 'Meta Knight' and ctx.unlock_metaknight == False:
                            async_start(ctx.send_msgs(
                                [{"cmd": "Set",
                                  "key": (str(ctx.username) + "_unlock_metaknight"),
                                  "operations": [{"operation": "replace", "value": True}]
                                  }]))
                            ctx.unlock_metaknight = True
                        # For Yin-Yarn give patch for dramatic effect
                        elif item == 'Yin-Yarn':
                            level = 0x906A9163
                            if dme.read_byte(level) == 0x00:
                                dme.write_byte(level, 0x01)
                                break

                        elif dme.read_byte(0x906A7067 + (unlock_hops * level_offset)) == 0x01:
                            # And the normal levels will just unlock normally
                            if dme.read_byte(0x906A7067 + (unlock_hops * level_offset)) == 0x01:
                                dme.write_byte(0x906A7067 + (unlock_hops * level_offset), 0x02)
                                break
                        break
                    unlock_hops += 1
                    
            elif item_name in chestItems:
                hops = 0
                tiny_hops = 1
                only_disk = False
                for item in chestItems:
                    if item_name == item:
                        if tiny_hops == 1 and not only_disk:
                            dme.write_byte(0x906A80EF + (hops * 12), 0x01)
                            break
                        if tiny_hops == 2 and not only_disk:
                            dme.write_byte(0x906A80EF + (hops * 12) + (12 * 125), 0x01)
                            break
                        if tiny_hops == 3 or only_disk:
                            disk_hops = 0
                            for disk in diskOrder:
                                if item == disk:
                                    dme.write_byte(0x906A8AC7 + (disk_hops * 12), 0x01)
                                    break
                                disk_hops += 1
                    else:
                        tiny_hops += 1
                        if tiny_hops == 4:
                            hops += 1
                            tiny_hops = 1
                            if hops >= 43:
                                only_disk = True

        redirect_boss_doors()

    def send_found_items():
        checked_list_id = [LOCATION_NAME_TO_ID['Start']]
        # Doors
        for item in doorLocations:
            hops = doorLocations.index(item)
            if dme.read_byte(0x906A7067 + (hops * 36)) == 3:
                # Check if door has a medal
                if dme.read_byte(0x906A7067 + (hops * 36) + 8) < 255:
                    checked_list_id.append(LOCATION_NAME_TO_ID[item])

        # Chests
        level_hops = 0
        item_hops = 0
        for item in chestLocations:
            if item_hops == 3:
                level_hops += 1
                item_hops = 0

            if item_hops == 0:
                if dme.read_byte(0x906A7067 + (level_hops * 36) + 24) in (1, 3, 5, 7):
                    checked_list_id.append(LOCATION_NAME_TO_ID[item])
            elif item_hops == 1:
                if dme.read_byte(0x906A7067 + (level_hops * 36) + 24) in (2, 3, 6, 7):
                    checked_list_id.append(LOCATION_NAME_TO_ID[item])
            elif item_hops == 2:
                if dme.read_byte(0x906A7067 + (level_hops * 36) + 24) in (4, 5, 6, 7):
                    checked_list_id.append(LOCATION_NAME_TO_ID[item])
            item_hops += 1

        # Send found checks to server
        async_start(ctx.send_msgs([{"cmd": "LocationChecks", "locations": checked_list_id}]))

        #Yin-Yarn
        if dme.read_byte(0x906A7067 + (49 * 36) + 8) < 255:
            async_start(ctx.send_msgs([{"cmd": "StatusUpdate", "status": 30}]))

    def redirect_boss_doors():
        # Patch Castle
        if ctx.unlock_castle:
            dme.write_bytes(0x906A7068, b"\x90\x6C\x3D\x10")
        else:
            # Credits Room softlock
            dme.write_bytes(0x906A7068, b"\x90\x6C\x46\x70")
        # Fangora
        if ctx.unlock_fangora:
            dme.write_bytes(0x906A7674, b"\x90\x6C\x45\x20")
        else:
            dme.write_bytes(0x906A7674, b"\x90\x6C\x46\x70")
        # Hot Wings
        if ctx.unlock_hotwings:
            dme.write_bytes(0x906A7698, b"\x90\x6C\x45\x50")
        else:
            dme.write_bytes(0x906A7698, b"\x90\x6C\x46\x70")
        # Squashini
        if ctx.unlock_squashini:
            dme.write_bytes(0x906A76BC, b"\x90\x6C\x45\x80")
        else:
            dme.write_bytes(0x906A76BC, b"\x90\x6C\x46\x70")
        # Capamari
        if ctx.unlock_capamari:
            dme.write_bytes(0x906A76E0, b"\x90\x6C\x45\xB0")
        else:
            dme.write_bytes(0x906A76E0, b"\x90\x6C\x46\x70")
        # King Dedede
        if ctx.unlock_kingdedede:
            dme.write_bytes(0x906A7704, b"\x90\x6C\x45\xE0")
        else:
            dme.write_bytes(0x906A7704, b"\x90\x6C\x46\x70")
        # Meta Knight
        if ctx.unlock_metaknight:
            dme.write_bytes(0x906A7728, b"\x90\x6C\x46\x10")
        else:
            dme.write_bytes(0x906A7728, b"\x90\x6C\x46\x70")

    def relock_first_levels():
        # If these doors are unlocked
        # receive_items() will correct that
        if dme.read_byte(0x906A7067 + (1 * 36)) == 0x02:
            dme.write_byte(0x906A7067 + (1 * 36), 0x01)
        if dme.read_byte(0x906A7067 + (7 * 36)) == 0x02:
            dme.write_byte(0x906A7067 + (7 * 36), 0x01)
        if dme.read_byte(0x906A7067 + (13 * 36)) == 0x02:
            dme.write_byte(0x906A7067 + (13 * 36), 0x01)
        if dme.read_byte(0x906A7067 + (19 * 36)) == 0x02:
            dme.write_byte(0x906A7067 + (19 * 36), 0x01)
        if dme.read_byte(0x906A7067 + (25 * 36)) == 0x02:
            dme.write_byte(0x906A7067 + (25 * 36), 0x01)
        if dme.read_byte(0x906A7067 + (31 * 36)) == 0x02:
            dme.write_byte(0x906A7067 + (31 * 36), 0x01)
        if dme.read_byte(0x906A7067 + (37 * 36)) == 0x02:
            dme.write_byte(0x906A7067 + (37 * 36), 0x01)

    def treasures_reset():
        # "Rows" refer to where the items are in relation to the treasures picker in Kirby's Pad.
        #Top row
        loop_num = 0
        while loop_num < 43:
            dme.write_byte(0x906A80EF + (loop_num * 12), 0x00)
            loop_num += 1

        # Bottom row
        loop_num = 0
        while loop_num < 43:
            dme.write_byte(0x906A80EF + (loop_num * 12) + (12 * 125), 0x00)
            loop_num += 1

        # Disks
        loop_num = 0
        while loop_num < 52:
            dme.write_byte(0x906A8AC7 + (loop_num * 12), 0x00)
            loop_num += 1


    while not ctx.exit_event.is_set():
        try:
            #If connected to Dolphin
            if dme.is_hooked():
                #Check if game is Kirby Epic Yarn
                if dme.read_bytes(0x80000000, 6) != b"RK5E01":
                    logger.info("Error lost connection. WRONG GAME!")
                    logger.info("Reconnecting to Dolphin in 5 seconds...")
                    un_hook_op()
                    await asyncio.sleep(5)

                # Check if save file 1 or tile screen are loaded
                elif dme.read_byte(0x906A6C4F) in range(0x01, 0xFE):
                    logger.info("Error lost connection. Please load save file 1!")
                    logger.info("Reconnecting to Dolphin in 5 seconds...")
                    un_hook_op()
                    await asyncio.sleep(5)

                # If connected to Dolphin
                else:
                    # New game setup
                    if ctx.scheduleSetup:
                        if dme.read_byte(0x906A6C4F) == 0xFF:
                            file_setup_task()
                        else:
                            logger.info("Setup can not continue\nPlease return to the title screen.")
                            ctx.scheduleSetup = False

                    if dme.read_byte(0x906A6C4F) == 0x00:
                        if (dme.read_bytes(0x906A7010, 4) == b'ROOM') & (ctx.stateRadioButton == 'inLevel'):
                            ctx.scheduleSendItems = True
                            ctx.scheduleReceiveItems = True
                            ctx.stateRadioButton = 'onMap'
                        elif (dme.read_bytes(0x906A7010, 4) != b'ROOM') & (ctx.stateRadioButton == 'onMap'):
                            ctx.stateRadioButton = 'inLevel'
                        ctx.isFileOneLoaded = True
                    else:
                        ctx.stateRadioButton = 'inLevel'
                        ctx.isFileOneLoaded = False

                    if (dme.read_byte(0x906A6C4F) == 0x00) and (ctx.slot is not None):
                        if ctx.scheduleSendItems:
                            send_found_items()
                            await asyncio.sleep(2)
                        if ctx.scheduleReceiveItems:
                            receive_items()


                    ctx.scheduleReceiveItems = False
                    ctx.scheduleSendItems = False
                    await asyncio.sleep(2)

            #If dolphin not connected
            else:
                logger.info("Attempting to connect to Dolphin...")
                dme.hook()
                if dme.is_hooked():
                    # Check if game is Kirby Epic Yarn
                    if dme.read_bytes(0x80000000, 6) != b"RK5E01":
                        logger.info("Error connecting. WRONG GAME!")
                        logger.info("Reconnecting to Dolphin in 5 seconds...")
                        un_hook_op()
                        await asyncio.sleep(5)

                    # Check if save file 1 or tile screen are loaded
                    elif dme.read_byte(0x906A6C4F) in range(0x01, 0xFE):
                        logger.info("Error connecting. Please load save file 1!")
                        logger.info("Reconnecting to Dolphin in 5 seconds...")
                        un_hook_op()
                        await asyncio.sleep(5)

                    # If connected to Dolphin
                    else:
                        ctx.isDolphinConnected = True
                        logger.info("Connected to Dolphin!")
                else:
                    logger.info("Connection to Dolphin failed. Trying again in 5 seconds...")
                    await asyncio.sleep(5)

        except Exception as error:
            un_hook_op()
            logger.info("Generic Error:")
            logger.info(error)

async def main():
    ctx = KirbyYarnContext()
    ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")

    if gui_enabled:
        ctx.run_gui()
    ctx.run_cli()
    await asyncio.sleep(1)

    ctx.dolphinLoop = asyncio.create_task(dolphin_loop(ctx), name="DolphinLoop")

    await ctx.exit_event.wait()
    await ctx.shutdown()
    if ctx.dolphinLoop:
        await ctx.dolphinLoop

def client():
    import colorama

    parser = get_base_parser(description="Kirby's Epic Yarn Client")

    # use colorama to display colored text highlighting on windows
    colorama.just_fix_windows_console()

    asyncio.run(main())
    colorama.deinit()

if __name__ == "__main__":
    client()