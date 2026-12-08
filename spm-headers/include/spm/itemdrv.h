/*
    itemdrv handles in-world items
*/

#pragma once

#include <common.h>
#include <spm/evtmgr.h>
#include <spm/filemgr.h>
#include <spm/icondrv.h>
#include <wii/mtx.h>

CPP_WRAPPER(spm::itemdrv)

USING(spm::evtmgr::EvtScriptCode)
USING(spm::evtmgr::EvtVar)
USING(spm::filemgr::FileEntry)
USING(spm::icondrv::IconEntry)
USING(wii::mtx::Vec2)
USING(wii::mtx::Vec3)

#define ITEM_NAME_MAX 12

typedef struct
{
/* 0x00 */ u32 flags;
/* 0x04 */ char name[ITEM_NAME_MAX];
/* 0x10 */ s16 type;
/* 0x12 */ s16 behaviour;
/* 0x14 */ Vec3 position;
/* 0x20 */ f32 scale;
/* 0x24 */ IconEntry * icon;
/* 0x28 */ s32 animPoseId;
/* 0x2C */ EvtVar switchNumber;
/* 0x30 */ EvtScriptCode * pickupScript;
/* 0x34 */ s16 action;
/* 0x36 */ s16 actionState;
/* 0x38 */ f32 spawnBlkYPos;
/* 0x3C */ f32 moveAngle;
/* 0x40 */ f32 moveAngle2;
/* 0x44 */ Vec2 moveSpeed;
/* 0x4C */ f32 moveSpeedBounceDecay;
/* 0x50 */ u64 time_0x50;
/* 0x58 */ u64 time_0x58;
/* 0x60 */ u64 time_0x60;
/* 0x68 */ u64 time_0x68;
/* 0x70 */ u64 perishTimer;
/* 0x78 */ Unk unknown_0x78;
/* 0x7C */ u32 flagsBackup;
/* 0x80 */ s32 coinSwId;
/* 0x84 */ u8 numLeapSfxPlayed;
} ItemEntry;
SIZE_ASSERT(ItemEntry, 0x88)

typedef struct
{
/* 0x00 */ s32 num; // 0x100
/* 0x04 */ ItemEntry * entries; // array of num
/* 0x08 */ u8 unknown_0x8[0x64 - 0x8];
/* 0x64 */ s32 tutorialWindowId;
/* 0x68 */ u8 unknown_0x68[0x80 - 0x68];
} ItemWork;
SIZE_ASSERT(ItemWork, 0x80)

DECOMP_STATIC(ItemWork itemdrv_work)
DECOMP_STATIC(ItemWork * itemdrv_wp)

/*
    Returns a pointer to the ItemWork instance
*/
ItemWork * itemGetWork();

/*
    Initialise data used by item functions
*/
void itemInit();
void itemReInit();

UNKNOWN_FUNCTION(func_80077724)

/*
    Handles the effect on the player and sound effects of picking up an item
*/
void itemHandlePickupEffect(Vec3 * itemPos, s32 itemType);

UNKNOWN_FUNCTION(func_80077c48)
UNKNOWN_FUNCTION(func_80077c90)

/*
    Updates items
*/
void itemMain();

/*
    Spawns an item
    Switch number is the script variable (usually GSWF) indicating if it's already been collected
*/
ItemEntry * itemEntry(const char * name, s32 type, s32 behaviour, f32 x, f32 y, f32 z,
                      EvtScriptCode * pickupScript, EvtVar switchNumber);

/*
    Despawns an item
*/
void itemDelete(const char * name);

/*
    Gets an ItemEntry by name
*/
ItemEntry * itemNameToPtr(const char * name);

UNKNOWN_FUNCTION(func_80079468)
UNKNOWN_FUNCTION(func_800795b8)
UNKNOWN_FUNCTION(func_80079814)
UNKNOWN_FUNCTION(func_80079df4)
UNKNOWN_FUNCTION(func_8007a2e0)
UNKNOWN_FUNCTION(func_8007a598)

/*
    Handles pickup behavior for inventory items (anything added to pouch)
    Runs every frame the player is in an item pickup state
*/
s32 itemCollectPouchItem(ItemEntry * entry);

/*
    Handles most of the pickup behaviour for non-inventory items (deletion, xp, switchNumber etc)
    Calls itemHandlePickupEffect for the rest
*/
s32 itemCollect(s32 entryId, ItemEntry * entry);

UNKNOWN_FUNCTION(func_8007bc2c)

/*
    Converts an item type name to the id for that item type
    Type names are the name field from items.txt with the following prefixes
        - ITEM_ID_USE_ for items with ids in the range 65-119 (inclusive)
        - ITEM_ID_COOK_ for items with ids in the range 120-215 (inclusive)
        - ITEM_ID_CARD_ for items with ids in the range 282-537 (inclusive)
    (Items that don't fall within any of these ranges can not be used)
*/
s32 itemTypeNameToId(const char * typeName);

UNKNOWN_FUNCTION(func_8007be24)
UNKNOWN_FUNCTION(func_8007bee4)
UNKNOWN_FUNCTION(func_8007c3b8)
UNKNOWN_FUNCTION(func_8007c8ec)
UNKNOWN_FUNCTION(func_8007ce34)
UNKNOWN_FUNCTION(func_8007cfc0)
UNKNOWN_FUNCTION(func_8007d1f4)
UNKNOWN_FUNCTION(func_8007d454)
UNKNOWN_FUNCTION(func_8007d568)
UNKNOWN_FUNCTION(func_8007d684)

/*
    Sets the current animation of an item
*/
void itemSetAnim(char * itemName,char * animName);

UNKNOWN_FUNCTION(func_8007d868)

/*
    Checks for the existence of any items in the world with
    the specified item type id
*/
bool itemCheckForId(s32 typeId);

UNKNOWN_FUNCTION(func_8007d8fc)
UNKNOWN_FUNCTION(func_8007dc24)
UNKNOWN_FUNCTION(func_8007dd50)
UNKNOWN_FUNCTION(func_8007dd60)
UNKNOWN_FUNCTION(func_8007de50)
UNKNOWN_FUNCTION(func_8007e0e4)

CPP_WRAPPER_END()
