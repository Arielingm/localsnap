import os
def SDK_download_images_from_camera_list(cam_list,imagedir,downloadir):
    """
    """
    os.makedirs(imagedir, exist_ok=True)
    filename_format     = "{}_"
    for dict in cam_list:
        ip              = dict["ip"]
        user            = dict["user"]
        pasw            = dict["pasw"]
        channels        = " ".join([ str(chnum) for chnum,_,_ in dict["channels"]])
        print("*******************************************************")
        print(type(channels))
        print(channels)
        filename_prefix = os.path.join(imagedir, filename_format.format(ip))
        comando         = "{} {} {} {} {} {} {}".format(
                            downloadir+"/Cbuild/Download_jpg",
                            ip,
                            "8000",
                            user,
                            pasw,
                            filename_prefix,
                            channels
                            )
        print(comando)                            
        os.system(comando)
