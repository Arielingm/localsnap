/*
Compile with:
g++ -std=c++0x -o download/Cbuild/Download_jpg download/Cbuild/Download_jpg.cpp  -lhcnetsdk -lHCCore -lhpr -lHCCoreDevCfg  -L ./download/Cbuild/lib -L ./download/Cbuild/lib/HCNetSDKCom
*/
/*
contendor:
g++ -std=c++11 -o download/Cbuild/Download_jpg download/Cbuild/Download_jpg.cpp -lhcnetsdk -lHCCore -lhpr -lHCCoreDevCfg -L ./download/Cbuild/lib -L ./download/Cbuild/lib/HCNetSDKCom


g++ -std=c++0x -o heatmap/download/Cbuild/Download_jpg heatmap/download/Cbuild/Download_jpg.cpp -lhcnetsdk -lHCCore -lhpr -lHCCoreDevCfg -L ./heatmap/download/Cbuild/lib -L ./heatmap/download/Cbuild/lib/HCNetSDKCom
*/

#include <iostream>
#include <thread>
#include <vector>
#include "HCNetSDK.h"
#include <stdio.h>
#include <cstring>
#include <unistd.h>
#include <stdlib.h>
#include <ctime>
#include <string>
using namespace std;

void capture_image(LONG lUserID, int channel, const string& path, const char* host) {
    NET_DVR_JPEGPARA JpegPara = {0};
    JpegPara.wPicSize = 0xff;  // Auto
    JpegPara.wPicQuality = 0;  // Best quality

    string filename = path + std::to_string(channel) + ".jpg";
    char cstr[256];
    strncpy(cstr, filename.c_str(), sizeof(cstr) - 1);
    cstr[sizeof(cstr) - 1] = '\0';

    bool Capture = NET_DVR_CaptureJPEGPicture(lUserID, channel, &JpegPara, cstr);
    if (!Capture) {
        printf("ERROR,%d,%s,%d\n", NET_DVR_GetLastError(), host, channel);
    }
}

int main(int argc, char *argv[]) {
    if (argc < 7) {
        cerr << "Usage: " << argv[0] << " <ip> <port> <user> <pass> <path> <channels...>" << endl;
        return 1;
    }

    char *host = argv[1];
    int port = atoi(argv[2]);
    char *user = argv[3];
    char *password = argv[4];
    string path = argv[5];

    int num_channels = argc - 6;
    vector<int> channels;
    for (int i = 0; i < num_channels; i++) {
        channels.push_back(atoi(argv[6 + i]));
    }

    NET_DVR_Init();
    NET_DVR_SetConnectTime(5000, 2);
    NET_DVR_SetReconnect(1000, true);

    NET_DVR_USER_LOGIN_INFO loginInfo = {0};
    loginInfo.bUseAsynLogin = 0;
    loginInfo.wPort = port;
    strcpy(loginInfo.sDeviceAddress, host);
    strcpy(loginInfo.sUserName, user);
    strcpy(loginInfo.sPassword, password);
    NET_DVR_DEVICEINFO_V40 deviceInfo;

    LONG lUserID = NET_DVR_Login_V40(&loginInfo, &deviceInfo);
    if (lUserID < 0) {
        printf("ERROR,X,%d,%s,all-login\n", NET_DVR_GetLastError(), host);
        NET_DVR_Cleanup();
        return -1;
    }

    // Crear un thread por canal
    vector<thread> threads;
    for (int channel : channels) {
        threads.emplace_back(capture_image, lUserID, channel, path, host);
    }

    // Esperar a que todos los threads terminen
    for (auto &t : threads) {
        t.join();
    }

    NET_DVR_Logout(lUserID);
    NET_DVR_Cleanup();
    return 0;
}
